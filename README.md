# [mavowow.com](https://mavowow.com) · Mavowow OpenAPI examples

[简体中文](README.zh-CN.md) · [API reference](https://mavowow.com/en/openapi/reference) · [API access](https://mavowow.com/en/openapi?utm_source=github&utm_medium=referral&utm_campaign=developer_resources&utm_content=api_docs)

Use one photo of black headphones to plan two requests. In the still, a rim light separates the earcups from a dark desk. In the video, a reflection travels along the headband while the headphones stay still. The same source photo drives both requests.

## Try it offline

Run these commands from this directory with Python 3.9+ and its standard library.

```sh
python3 demo.py
python3 -B -m unittest -v
```

The walkthrough prints a sample catalog, request bodies, task IDs and status changes. All responses, model IDs and URLs in the walkthrough are fictional. Neither command needs a key or makes a network request.

| Goal | Request under `/openapi/v1` | What to check |
|---|---|---|
| Pick models | `GET /models` | Check the required mode and available settings for each model. |
| Create one still | `POST /images/generations` | With a photo, use `mode=edit`. Without one, use `generate`. The image count is fixed at one. |
| Animate a first frame | `POST /videos/generations` | With a photo, use `video_mode=i2v_first`. Without one, use `t2v`. |
| Retrieve a task | `GET /tasks/{task_id}` | Keep `data.id` from submission. Read `output` when the task succeeds. |

## Run one request against the API

**Generation may consume credits.** Keep the API key in the server environment as `MAVOWOW_API_KEY`. Never put it in a command argument, browser client or commit. Use a trusted terminal. A task response can contain private asset links.

1. Run `python3 demo.py --live models`. Set `IMAGE_MODEL` and `VIDEO_MODEL` to IDs that support the modes above. Check costs and model defaults first.
2. Set `PHOTO` to a publicly accessible HTTPS URL for a photo you can share. Avoid confidential images or signed URLs in command arguments. Preview both request bodies locally.

```sh
python3 demo.py image --model "$IMAGE_MODEL" --photo "$PHOTO"
python3 demo.py video --model "$VIDEO_MODEL" --photo "$PHOTO"
```

3. Choose **one** command below. Set its `IMAGE_JOB` or `VIDEO_JOB` variable to a distinct, persistent idempotency key for that job, such as a UUID. The key accepts 8–128 ASCII letters, digits or characters from `._:-`. Keep it with the exact request body. Add `--prompt "Your description"` with your own description to both the preview and submission if needed.

```sh
# Submit one image request
python3 demo.py --live image --model "$IMAGE_MODEL" --photo "$PHOTO" \
  --idempotency-key "$IMAGE_JOB" --confirm-spend

# Separate, optional video request
python3 demo.py --live video --model "$VIDEO_MODEL" --photo "$PHOTO" \
  --idempotency-key "$VIDEO_JOB" --confirm-spend
```

4. A `201` response with `queued` means the task is waiting. Save the returned `data.id` with the SKU and intended placement. Set `TASK_ID` to that ID and query once with `python3 demo.py --live task "$TASK_ID"`. Wait between reads while the status is `queued` or `processing`. Stop at `succeeded`, `failed` or `canceled`. The script prints JSON and leaves downloading to you.

On a timeout or 5xx, wait and reuse the same body and idempotency key. A replay can return HTTP 200 and the original task. Check `Idempotent-Replayed`. On 429, respect `Retry-After` or wait for active jobs. The example never retries automatically.

Before publication, compare the hinge, earcups and headband with the source. Check the first, middle and last frames for shape changes.

**Scope** · Checked against the [English](https://mavowow.com/en/openapi/reference) and [Chinese](https://mavowow.com/zh/openapi/reference) v1 references on 2026-12-15. Tests cover local behavior and simulated HTTP exchanges. Live availability, output quality and charges have not been verified.
