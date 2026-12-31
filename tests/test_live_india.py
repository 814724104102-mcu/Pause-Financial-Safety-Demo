import io
import shutil
import wave
from unittest.mock import patch
from PIL import Image, ImageDraw, ImageFont
import pytest
import zxingcpp as z
from live import media
from live.__main__ import Monitor


def qr_sample():
    uri = "upi://pay?pa=store@upi&pn=Stationery&am=500&cu=INR"
    qr = z.write_barcode_to_image(
        z.create_barcode(uri, z.BarcodeFormat.QRCode), scale=8
    )
    file = io.BytesIO()
    Image.frombytes("L", memoryview(qr).shape[::-1], bytes(qr)).save(file, format="PNG")
    return file.getvalue()


def test_real_qr():
    uri = media.extract("qr", qr_sample(), "en")
    result = Monitor().action("/upi", dict(text=uri, name="Books", amount="50"))
    assert result["score"] >= 80 and result["details"]["name"] == "Mismatch"


def test_unreadable():
    with pytest.raises(ValueError):
        media.extract("qr", b"not an image", "en")


@pytest.mark.skipif(
    not shutil.which("tesseract") or not shutil.which("fc-match"),
    reason="needs Tesseract and fonts",
)
def test_ocr():
    image = Image.new("RGB", (720, 100), "white")
    try:
        font = ImageFont.truetype("DejaVuSans.ttf", 36)
    except OSError:
        pytest.skip("No local test font")
    ImageDraw.Draw(image).text(
        (16, 20), "Please share your PIN now", font=font, fill="black"
    )
    raw = io.BytesIO()
    image.save(raw, format="PNG")
    extracted = media.extract("ocr", raw.getvalue(), "en")
    assert Monitor().action("/check", dict(message=extracted))["score"] >= 60


def test_voice_contract(tmp_path, monkeypatch):
    model = tmp_path / "offline.bin"
    model.touch()
    monkeypatch.setenv("PAUSE_WHISPER_MODEL", str(model))
    raw = io.BytesIO()
    with wave.open(raw, "wb") as audio:
        audio.setparams((1, 2, 16000, 0, "NONE", "not compressed"))
        audio.writeframes(bytes(3200))
    with patch.object(media, "run", return_value="Test transcript") as call:
        assert media.extract("voice", raw.getvalue(), "ta") == "Test transcript"
        assert "ta" in call.call_args.args[0]


def test_import_history_review_delete():
    m = Monitor()
    data = m.action(
        "/import",
        {
            "csv": "Date,Time,Description,Debit,Reference\n01/01/2026,10:10,Shop,200,A\n01/01/2026,10:11,Shop,200,B"
        },
    )
    second = data["indian"][0]
    assert second["score"] >= 60
    assert m.action("/review", {"id": second["id"]})["indian"][0]["reviewed"]
    with pytest.raises(ValueError):
        m.action("/import", dict(csv="broken"))
    assert len(m.indian) == 2
    assert m.action("/forget", {})["indian"] == []


def test_no_midnight_burst():
    m = Monitor()
    data = m.action(
        "/import",
        {
            "csv": "Date,Description,Debit,Reference\n01/01/2026,Shop,200,A\n01/01/2026,Shop,200,B"
        },
    )
    assert all(row["score"] == 0 for row in data["indian"])
