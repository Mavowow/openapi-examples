"""One SKU, two Mavowow OpenAPI tasks. Offline unless --live is explicit."""

import argparse
from http.client import HTTPException, HTTPSConnection
import json
import os
import re
import sys
from urllib.parse import quote, urlsplit

HOST = "open-api.mavowow.com"
BASE = "/openapi/v1"
PROMPTS = {
    "image": "Black over-ear headphones on a charcoal desk. Separate the earcups "
             "from the background with soft rim light. Keep the hinge shape.",
    "video": "Black over-ear headphones on a charcoal desk. Lock the camera and "
             "move a soft reflection along the headband. Keep both earcups still.",
}


def payload(kind, model, prompt, photo=None):
    if len("".join(prompt.split())) < 3:
        raise ValueError("Use at least three non-whitespace characters.")
    if not model.strip():
        raise ValueError("Choose a model from the current catalog.")
    body = {"model": model, "prompt": prompt}
    if photo is not None:
        url = urlsplit(photo)
        if url.scheme != "https" or not url.hostname or url.username is not None:
            raise ValueError("Use a public HTTPS photo URL without embedded credentials.")
        body["image_urls"] = [photo]
    if kind == "image":
        body.update(mode="edit" if photo else "generate", count=1)
    else:
        body["video_mode"] = "i2v_first" if photo else "t2v"
    return body


def offline_demo():
    # A made-up catalog and task history. No live model IDs, URLs or media.
    print("OFFLINE | simulated responses | no network or credits")
    catalog = {"image": "demo-photo", "video": "demo-motion"}
    print("GET", BASE + "/models", json.dumps(catalog))
    for kind, model in catalog.items():
        path = BASE + "/" + kind + "s/generations"
        body = payload(kind, model, PROMPTS[kind], "https://example.invalid/sku01.jpg")
        print("POST", path, "Idempotency-Key: sku01-" + kind)
        print(json.dumps(body, indent=2))
        task_id = "mock-" + kind
        print("201", json.dumps({"data": {"id": task_id, "status": "queued"}}))
        for status in ("processing", "succeeded"):
            print("GET", BASE + "/tasks/" + task_id, "->", status)
        print("output: [simulated " + kind + "]")


def request(path, body=None, idempotency_key=None):
    """Only call the documented host. Never forward secrets across redirects."""
    secret = os.getenv("MAVOWOW_API_KEY", "").strip()
    if not secret or not secret.isascii() or not secret.isprintable() or " " in secret:
        raise ValueError("Set MAVOWOW_API_KEY in a trusted server environment.")
    headers = {"Authorization": "Bearer " + secret, "Accept": "application/json"}
    data = None
    if body is not None:
        if not re.fullmatch(r"[A-Za-z0-9._:-]{8,128}", idempotency_key or ""):
            raise ValueError("Use an 8–128 character idempotency key (A–Z, a–z, 0–9, . _ : -).")
        headers["Idempotency-Key"] = idempotency_key
        headers["Content-Type"] = "application/json"
        data = json.dumps(body).encode()
    conn = HTTPSConnection(HOST, timeout=30)
    try:
        conn.request("GET" if data is None else "POST", BASE + path, data, headers)
        response = conn.getresponse()
        raw = response.read()
        replay = response.getheader("Idempotent-Replayed")
        retry = response.getheader("Retry-After")
        print("HTTP", response.status, file=sys.stderr)
        for name, value in [("Idempotent-Replayed", replay), ("Retry-After", retry)]:
            if value:
                print(name, json.dumps(value.replace(secret, "[redacted]")), file=sys.stderr)
        try:
            result = json.loads(raw)
        except ValueError:
            raise ValueError("Expected a JSON response. Check task history before retrying.") from None
        if not 200 <= response.status < 300:
            # Error messages can echo a prompt, input URL or credential. Omit them.
            root = result if isinstance(result, dict) else {}
            error = root.get("error")
            error = error if isinstance(error, dict) else {}
            fields = {
                "code": error.get("code"),
                "request_id": root.get("request_id") or error.get("request_id"),
            }
            raise ValueError(json.dumps(fields).replace(secret, "[redacted]"))
        print(json.dumps(result, indent=2).replace(secret, "[redacted]"))
    finally:
        conn.close()


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--live", action="store_true", help="send one HTTPS request")
    commands = parser.add_subparsers(dest="action")
    commands.add_parser("models", help="read the catalog")
    task = commands.add_parser("task", help="read one task once")
    task.add_argument("id")
    for kind in PROMPTS:
        cmd = commands.add_parser(kind, allow_abbrev=False, help="preview or create one task")
        cmd.add_argument("--model", required=True)
        cmd.add_argument("--prompt", default=PROMPTS[kind])
        cmd.add_argument("--photo", help="public HTTPS image for edit or first frame")
        cmd.add_argument("--idempotency-key", help="reuse only for the identical request")
        cmd.add_argument("--confirm-spend", action="store_true", help="accept possible credit usage")
    args = parser.parse_args(argv)
    if args.action is None:
        if args.live:
            parser.error("Choose models, image, video or task.")
        offline_demo()
    elif args.action in PROMPTS:
        body = payload(args.action, args.model, args.prompt, args.photo)
        path = "/" + args.action + "s/generations"
        if not args.live:
            print("OFFLINE preview | POST", BASE + path)
            print(json.dumps(body, indent=2, ensure_ascii=False))
        elif not args.confirm_spend or not args.idempotency_key:
            parser.error("A live generation requires --confirm-spend and --idempotency-key.")
        else:
            request(path, body, args.idempotency_key)
    elif not args.live:
        parser.error("Reads require --live. Run without arguments for an offline walkthrough.")
    elif args.action == "models":
        request("/models")
    else:
        if not args.id.strip() or args.id in {".", ".."}:
            parser.error("Provide the task ID.")
        request("/tasks/" + quote(args.id, safe=""))


if __name__ == "__main__":
    try:
        main()
    except (OSError, HTTPException):
        sys.exit("Connection failed. A submitted job may exist. Keep the original body and idempotency key.")
    except ValueError as exc:
        sys.exit(str(exc))
