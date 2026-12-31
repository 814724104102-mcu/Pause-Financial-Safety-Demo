import json
import threading
from http.client import HTTPConnection

from live.__main__ import create


def test_stream_requires_local_session_and_keeps_bank_feeds_separate():
    with create() as server:
        threading.Thread(target=server.serve_forever, daemon=True).start()
        headers = {
            "Content-Type": "application/json",
            "Authorization": "Bearer " + server.token,
            "Origin": "http://" + server.host,
        }

        def post(path, data=None, **override):
            conn = HTTPConnection(server.host, timeout=4)
            conn.request(
                "POST", "/sandbox/" + path, json.dumps(data or {}), headers | override
            )
            return conn.getresponse()

        try:
            for path in ("stream", "grant"):
                assert post(path, Authorization="").status == 403
                assert post(path, Origin="https://example.org").status == 403
            assert post("start", {"interval": 2}).status == 400
            with post("stream") as response:
                assert response.status == 200
                assert response.headers["Cache-Control"] == "no-store"
                assert json.loads(response.readline())["account"] == ""
                assert (
                    post("grant", {"account": "campus", "consent": True}).status == 200
                )
                assert json.loads(response.readline())["account"] == "campus"
                assert post("inject", {"scenario": "burst"}).status == 200
                assert len(json.loads(response.readline())["items"]) == 5
                live = server.monitor.snapshot()
                assert not live["indian"] and not live["items"]
                assert not live["feed"]["received"]
                assert post("revoke").status == 200
                assert not json.loads(response.readline())["items"]
        finally:
            server.shutdown()
