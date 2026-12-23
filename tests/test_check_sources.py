"""check_sources.py against a local server with known answers. No internet needed."""
import contextlib
import csv
import io
import json
import sys
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "plugins/external-data-scout/scripts"))

import check_sources  # noqa: E402

JSON = "application/json"
HTML = "text/html; charset=utf-8"
ROUTES = {
    "/data": (200, JSON, '{"description": {"cdid": "ABCD", "title": "Retail value index"}, "months": [{"value": "1"}]}'),
    "/csv": (200, "text/csv", "observation_date,SERIES1\n2026-01-01,1.0\n"),
    "/page": (200, HTML, "<html><head><title>House price index</title></head></html>"),
    "/soft404": (200, HTML, "<html><head><title>Page not found</title></head></html>"),
    "/botcheck": (200, HTML, "<html><head><title>Just a moment...</title></head></html>"),
    "/badfield": (400, JSON, '{"error": true, "reason": "unknown variable"}'),
    "/nokey": (400, JSON, '{"error_message": "Variable api_key is not set"}'),
    "/forbidden": (403, HTML, "<html><title>403 Forbidden</title></html>"),
    "/limited": (429, JSON, "{}"),
    "/down": (503, HTML, "down"),
    "/empty": (200, JSON, ""),
    "/types": (200, JSON, '{"open": true, "end": null, "rate": 1.5}'),
    "/binary": (200, "application/octet-stream", "PK\x03\x04\x00,\x00,\n"),
    "/amp": (200, HTML, "<html><head><title>Food &amp; drink</title></head></html>"),
    "/": (200, HTML, "<html><head><title>Welcome</title></head></html>"),
    "/login": (200, HTML, "<html><head><title>Hello</title></head></html>"),
}


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def do_GET(self):
        path = self.path.split("?")[0]
        if path in ("/moved", "/retired", "/members"):
            self.send_response(301)
            self.send_header("Location", {"/moved": "/page", "/retired": "/", "/members": "/login"}[path])
            self.end_headers()
            return
        status, kind, body = ROUTES.get(path, (404, HTML, "<title>Not found</title>"))
        self.send_response(status)
        self.send_header("Content-Type", kind)
        self.end_headers()
        self.wfile.write(body.encode())


class CheckSources(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()
        cls.base = f"http://127.0.0.1:{cls.server.server_port}"

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()

    def claim(self, path, check, expect=""):
        url = path if ":" in path else self.base + path
        return check_sources.run_claim(
            {"id": "a", "claim": "c", "url": url, "check": check, "expect": expect}, timeout=5)

    def assert_verdict(self, verdict, path, check, expect=""):
        record = self.claim(path, check, expect)
        self.assertEqual(record["verdict"], verdict, f"{path} {check} {expect}: {record}")

    def test_passes(self):
        self.assert_verdict("PASS", "/data", "field", "months.value")
        self.assert_verdict("PASS", "/data", "value", "description.cdid=ABCD")
        self.assert_verdict("PASS", "/data", "title", "value index")
        self.assert_verdict("PASS", "/csv", "field", "SERIES1")
        self.assert_verdict("PASS", "/page", "page")
        self.assert_verdict("PASS", "/page", "title", "house price")

    def test_fails_when_the_source_says_otherwise(self):
        self.assert_verdict("FAIL", "/data", "field", "month_values")
        self.assert_verdict("FAIL", "/data", "value", "description.cdid=WXYZ")
        self.assert_verdict("FAIL", "/data", "title", "volume")
        self.assert_verdict("FAIL", "/csv", "field", "SERIES2")
        self.assert_verdict("FAIL", "/gone", "page")
        self.assert_verdict("FAIL", "/gone", "field", "months")
        self.assert_verdict("FAIL", "/soft404", "page")
        self.assert_verdict("FAIL", "/badfield", "field", "x")

    def test_cannot_check_is_never_a_pass_or_a_fail(self):
        for path in ("/forbidden", "/limited", "/down", "/nokey", "/botcheck", "/empty"):
            for check in ("page", "field"):
                self.assert_verdict("CANNOT CHECK", path, check, "" if check == "page" else "x")
        self.assert_verdict("CANNOT CHECK", "/page", "field", "x")
        self.assert_verdict("CANNOT CHECK", "http://127.0.0.1:1/x", "page")
        self.assert_verdict("CANNOT CHECK", "file:///etc/hosts", "page")
        self.assert_verdict("CANNOT CHECK", "/data", "shape", "x")
        self.assert_verdict("CANNOT CHECK", "/data", "field", "")

    def test_redirect_is_reported(self):
        self.assertIn("redirected", self.claim("/moved", "page")["reason"])

    def test_a_redirect_to_the_home_page_or_a_login_is_not_a_pass(self):
        self.assert_verdict("CANNOT CHECK", "/retired", "page")
        self.assert_verdict("CANNOT CHECK", "/members", "page")
        self.assert_verdict("PASS", "/login", "page")

    def test_values_that_are_not_text(self):
        for expect in ("open=true", "open=True", "end=null", "rate=1.5"):
            self.assert_verdict("PASS", "/types", "value", expect)
        self.assert_verdict("FAIL", "/types", "value", "open=false")
        self.assert_verdict("CANNOT CHECK", "/types", "value", "open")

    def test_a_binary_file_cannot_be_checked(self):
        self.assert_verdict("CANNOT CHECK", "/binary", "field", "x")

    def test_title_with_an_escaped_character(self):
        self.assert_verdict("PASS", "/amp", "title", "Food & drink")

    def test_a_key_the_source_repeats_is_not_saved(self):
        ROUTES["/repeat"] = (200, JSON, '{"request": {"apikey": "SECRET%2F123", "raw": "SECRET/123"}, "ok": 1}')
        with tempfile.TemporaryDirectory() as tmp:
            for name in ("api_key", "appid", "auth"):
                record = check_sources.run_claim(
                    {"id": "a", "claim": "c", "url": f"{self.base}/repeat?{name}=SECRET%2F123", "check": "field",
                     "expect": "request"}, timeout=5, bodies=Path(tmp))
                self.assertEqual(record["verdict"], "PASS")
                self.assertNotIn("SECRET", json.dumps(record))
                self.assertNotIn("SECRET", (Path(tmp) / "a.json").read_text())

    def test_hiding_keys_never_changes_the_verdict(self):
        # "keyword" and "author" look like key and auth; the page still has to be read as it is
        ROUTES["/find"] = (200, HTML, "<title>Series on inflation by Bernanke</title>")
        self.assert_verdict("PASS", "/find?keyword=inflation&author=Bernanke", "title", "inflation by Bernanke")
        ROUTES["/quoted"] = (200, JSON, r'{"note": "<a href=\"/x?key=abc\">x</a>", "months": 1}')
        with tempfile.TemporaryDirectory() as tmp:
            record = check_sources.run_claim(
                {"id": "a", "claim": "c", "url": self.base + "/quoted", "check": "field", "expect": "months"},
                timeout=5, bodies=Path(tmp))
            self.assertEqual(record["verdict"], "PASS", record)
            json.loads((Path(tmp) / "a.json").read_text())

    def test_a_key_cut_short_in_the_excerpt_is_not_saved(self):
        ROUTES["/long"] = (400, JSON, '{"error": "' + "x" * 175 + ' SECRET1234567890 is not a valid login"}')
        self.assertNotIn("SECRET", json.dumps(self.claim("/long?token=SECRET1234567890", "field", "x")))

    def test_keys_never_reach_the_saved_record(self):
        record = self.claim("/data?series=1&api_key=SECRET123&token=SECRET456", "field", "months")
        self.assertEqual(record["verdict"], "PASS")
        self.assertNotIn("SECRET", json.dumps(record))

    def test_the_live_response_is_saved_without_secrets_and_ignored_by_git(self):
        with tempfile.TemporaryDirectory() as tmp:
            bodies = Path(tmp) / "bodies"
            ROUTES["/echo"] = (200, JSON, '{"next": "https://x.test/p?api_key=SECRET789"}')
            record = check_sources.run_claim(
                {"id": "a", "claim": "c", "url": self.base + "/echo", "check": "field", "expect": "next"},
                timeout=5, bodies=bodies)
            saved = (bodies / "a.json").read_text()
            self.assertEqual(record["saved_body"], "bodies/a.json")
            self.assertIn("x.test", saved)
            self.assertNotIn("SECRET", saved)
            self.assertNotIn("SECRET", json.dumps(record))
            self.assertEqual((bodies / ".gitignore").read_text(), "*\n")

    def test_series_shorthand(self):
        self.assertEqual(check_sources.resolve("fred:ABC", "field"),
                         "https://fred.stlouisfed.org/graph/fredgraph.csv?id=ABC")
        self.assertEqual(check_sources.resolve("fred:ABC", "title"), "https://fred.stlouisfed.org/series/ABC")

    def test_command_line_exit_codes_and_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            def run(rows):
                path = Path(tmp) / "claims.csv"
                with open(path, "w", newline="") as fh:
                    writer = csv.writer(fh)
                    writer.writerow(["id", "claim", "url", "check", "expect"])
                    writer.writerows(rows)
                with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                    return check_sources.main([str(path), "--out", str(Path(tmp) / "out")])

            ok = ["a", "c", self.base + "/page", "page", ""]
            bad = ["b", "c", self.base + "/gone", "page", ""]
            unknown = ["d", "c", self.base + "/down", "page", ""]
            self.assertEqual(run([ok]), 0)
            self.assertEqual(run([ok, unknown]), 2)
            self.assertEqual(run([ok, bad, unknown]), 1)
            self.assertEqual(run([]), 2)
            self.assertEqual(run([ok, ok]), 2)
            self.assertEqual(run([["../x", "c", self.base + "/page", "page", ""]]), 2)
            saved = json.loads((Path(tmp) / "out/a.json").read_text())
            self.assertEqual(len(saved["sha256"]), 64)
            self.assertTrue((Path(tmp) / "out/results.md").exists())
            self.assertTrue((Path(tmp) / "out/bodies/a.html").exists())


if __name__ == "__main__":
    unittest.main()
