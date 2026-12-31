"""Bounded, offline media extraction."""

import io
import os
import subprocess
import tempfile
import threading
import wave
from pathlib import Path

workers = threading.BoundedSemaphore(2)


def extract(kind, raw, language):
    if language not in ("en", "hi", "ta") or not workers.acquire(blocking=False):
        raise ValueError("Unsupported language or media processor busy.")
    try:
        if kind == "voice":
            return voice(raw, language)
        from PIL import Image, ImageOps

        with Image.open(io.BytesIO(raw), formats=["PNG", "JPEG", "WEBP"]) as src:
            if src.width * src.height > 12000000:
                raise ValueError("Use an image under 12 megapixels.")
            image = ImageOps.exif_transpose(src).convert("RGB")
        if kind == "qr":
            import zxingcpp

            codes = zxingcpp.read_barcodes(image, formats=zxingcpp.BarcodeFormat.QRCode)
            if len(codes) != 1 or not 0 < len(codes[0].text) <= 3000:
                raise ValueError("Use a clear photo containing one QR code.")
            return codes[0].text
        if kind == "ocr":
            buf = io.BytesIO()
            image.save(buf, format="PNG")
            lang = {"en": "eng", "hi": "hin+eng", "ta": "tam+eng"}[language]
            return run(["tesseract", "stdin", "stdout", "-l", lang], buf.getvalue())
        raise ValueError("Unknown media type.")
    except (ImportError, FileNotFoundError):
        raise ValueError(
            "Missing local media tools. See the installation guide."
        ) from None
    except (OSError, wave.Error, EOFError, subprocess.SubprocessError):
        raise ValueError(
            "Could not read media. Check the file, language packs and installed tools."
        ) from None
    finally:
        workers.release()


def run(args, raw):
    result = subprocess.run(
        args,
        input=raw,
        capture_output=True,
        timeout=90,
        check=True,
        env={
            k: v
            for k, v in os.environ.items()
            if k in ("PATH", "HOME", "LANG", "TESSDATA_PREFIX", "LD_LIBRARY_PATH")
        },
    )
    text = result.stdout.decode("utf8", "replace").strip()
    if not 0 < len(text) <= 3000:
        raise ValueError(
            "No readable text or over 3,000 characters. Try a shorter sample."
        )
    return text


def voice(raw, language):
    model = Path(os.environ.get("PAUSE_WHISPER_MODEL", ""))
    if not model.is_file():
        raise ValueError(
            "Voice requires whisper-cli and PAUSE_WHISPER_MODEL. You can also paste a transcript."
        )
    with wave.open(io.BytesIO(raw)) as src:
        if (src.getnchannels(), src.getsampwidth(), src.getframerate()) != (
            1,
            2,
            16000,
        ) or not 0 < src.getnframes() <= 16000 * 90:
            raise ValueError("Use a mono 16 kHz 16-bit PCM WAV up to 90 seconds.")
        frames = src.readframes(src.getnframes())
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / "audio.wav"
        with wave.open(str(path), "wb") as out:
            out.setparams((1, 2, 16000, 0, "NONE", "not compressed"))
            out.writeframes(frames)
        return run(
            [
                "whisper-cli",
                "-m",
                str(model),
                "-f",
                str(path),
                "-l",
                language,
                "-nt",
                "-np",
            ],
            b"",
        )
