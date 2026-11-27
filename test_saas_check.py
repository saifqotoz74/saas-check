import io, json, os, tempfile, unittest, urllib.error
import saas_check as s


class R:
    def __init__(self, status, body): self.status, self._b = status, body.encode()
    def read(self, n=-1): return self._b
    def __enter__(self): return self
    def __exit__(self, *a): return False


def opener_for(resp):
    def o(req, timeout=10):
        if isinstance(resp, Exception): raise resp
        return resp
    return o


class T(unittest.TestCase):
    def test_ok(self):
        r = s.check({"url": "http://x", "expect_text": "hi"}, opener_for(R(200, "oh hi")))
        self.assertTrue(r["ok"])

    def test_wrong_status_and_text(self):
        r = s.check({"url": "http://x", "expect_text": "zzz"}, opener_for(R(200, "abc")))
        self.assertFalse(r["ok"]); self.assertIn("text not found", r["problem"])
        err = urllib.error.HTTPError("http://x", 503, "x", {}, io.BytesIO(b""))
        r = s.check({"url": "http://x"}, opener_for(err))
        self.assertIn("status 503", r["problem"])

    def test_statuspage(self):
        good = R(200, json.dumps({"status": {"indicator": "none"}}))
        bad = R(200, json.dumps({"status": {"indicator": "major"}}))
        self.assertTrue(s.check({"url": "http://u", "statuspage": True}, opener_for(good))["ok"])
        self.assertIn("major", s.check({"url": "http://u", "statuspage": True}, opener_for(bad))["problem"])

    def test_network_error(self):
        r = s.check({"url": "http://u"}, opener_for(OSError("dns fail")))
        self.assertFalse(r["ok"]); self.assertIn("dns fail", r["problem"])

    def test_exit_code(self):
        p = os.path.join(tempfile.mkdtemp(), "c.json")
        json.dump([{"url": "http://u"}], open(p, "w"))
        self.assertEqual(s.main([p], opener_for(R(200, ""))), 0)
        self.assertEqual(s.main([p], opener_for(R(500, ""))), 1)


if __name__ == "__main__":
    unittest.main()
