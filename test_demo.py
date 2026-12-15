"""Offline checks. The entire HTTPS transport is replaced for every test."""

from contextlib import ExitStack, redirect_stderr, redirect_stdout
import io
import json
import os
import unittest
from unittest.mock import patch

import demo


class DemoTests(unittest.TestCase):
    def setUp(self):
        self.secret = "mock-only-secret"
        self.output = io.StringIO()
        stack = ExitStack()
        self.addCleanup(stack.close)
        stack.enter_context(patch.dict(os.environ, {"MAVOWOW_API_KEY": self.secret}))
        stack.enter_context(redirect_stdout(self.output))
        stack.enter_context(redirect_stderr(self.output))
        self.transport = stack.enter_context(patch.object(demo, "HTTPSConnection"))
        self.conn = self.transport.return_value
        self.reply = self.conn.getresponse.return_value
        self.reply.status = 200
        self.reply.getheader.return_value = None
        self.reply.read.return_value = b'{"data":{"id":"demo","status":"queued"}}'

    def tearDown(self):
        self.assertNotIn(self.secret, self.output.getvalue())

    def test_default_walkthrough_and_preview_never_connect(self):
        demo.main([])
        demo.main(["video", "--model", "example", "--confirm-spend"])
        self.transport.assert_not_called()
        for label in ("OFFLINE", "/models", "/images/generations", "/videos/generations",
                      "queued", "processing", "succeeded", "t2v"):
            self.assertIn(label, self.output.getvalue())

    def test_required_flags_and_credentials(self):
        args = ["--live", "image", "--model", "sample"]
        for flags in ([], ["--confirm-spend"], ["--idempotency-key", "demo-image"]):
            with self.assertRaises(SystemExit):
                demo.main(args + flags)
        with self.assertRaises(ValueError):
            demo.main(args + ["--confirm-spend", "--idempotency-key", "short"])
        with patch.dict(os.environ, {"MAVOWOW_API_KEY": ""}), self.assertRaises(ValueError):
            demo.main(["--live", "models"])
        self.transport.assert_not_called()

    def test_image_and_video_modes(self):
        url = "https://example.invalid/item.jpg"
        for kind, field, text, reference in (("image", "mode", "generate", "edit"),
                                             ("video", "video_mode", "t2v", "i2v_first")):
            basic = demo.payload(kind, "sample", "abc")
            self.assertEqual(basic[field], text)
            self.assertNotIn("image_urls", basic)
            self.reply.status = 201
            demo.main(["--live", kind, "--model", "sample", "--photo", url,
                       "--confirm-spend", "--idempotency-key", "sku1-" + kind])
            self.transport.assert_called_with("open-api.mavowow.com", timeout=30)
            method, path, raw, headers = self.conn.request.call_args.args
            self.assertEqual((method, path), ("POST", "/openapi/v1/" + kind + "s/generations"))
            self.assertEqual(headers["Idempotency-Key"], "sku1-" + kind)
            self.assertEqual(headers["Authorization"], "Bearer " + self.secret)
            body = json.loads(raw)
            self.assertEqual(body[field], reference)
            self.assertEqual(body["image_urls"], [url])
            self.assertEqual(body.get("count"), 1 if kind == "image" else None)

    def test_invalid_inputs(self):
        for prompt, url in (("a b ", None), ("abc", "http://example.invalid/x.jpg"),
                            ("abc", "https://name:pw@example.invalid/x.jpg")):
            with self.assertRaises(ValueError):
                demo.payload("image", "sample", prompt, url)

    def test_reads_are_single_get_requests(self):
        demo.main(["--live", "models"])
        demo.main(["--live", "task", "a/b?c"])
        self.assertEqual([c.args[:2] for c in self.conn.request.call_args_list], [
            ("GET", "/openapi/v1/models"), ("GET", "/openapi/v1/tasks/a%2Fb%3Fc")])

    def test_replay_and_error_redaction(self):
        args = ["--live", "image", "--model", "sample", "--confirm-spend",
                "--idempotency-key", "sku01-main"]
        self.reply.getheader.side_effect = {"Idempotent-Replayed": "true"}.get
        self.reply.read.return_value = json.dumps({"echo": self.secret}).encode()
        demo.main(args)
        self.assertIn("Idempotent-Replayed", self.output.getvalue())
        self.reply.status = 429
        self.reply.read.return_value = json.dumps({
            "error": {"code": "rate_limit", "message": self.secret}, "request_id": "job1"
        }).encode()
        with self.assertRaisesRegex(ValueError, "rate_limit") as caught:
            demo.main(args)
        self.assertIn("job1", str(caught.exception))
        self.assertNotIn(self.secret, str(caught.exception))
        self.assertEqual(self.conn.request.call_count, 2)
        self.assertEqual(*self.conn.request.call_args_list)

    def test_timeout_does_not_resubmit(self):
        self.conn.getresponse.side_effect = TimeoutError
        with self.assertRaises(TimeoutError):
            demo.main(["--live", "video", "--model", "sample", "--confirm-spend",
                       "--idempotency-key", "sku01-video"])
        self.conn.request.assert_called_once()
        self.conn.close.assert_called_once()


if __name__ == "__main__":
    unittest.main()
