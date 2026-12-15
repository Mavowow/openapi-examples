# [mavowow.com](https://mavowow.com) · 商品套图里一张提交超时，怎么重试？ / How to retry one timed-out shot in a product set

## 简体中文

**只重试没拿到任务号的那张图。** 假设同一只蓝杯要做主图、书桌图和搁架图。书桌图提交超时，服务端可能已经创建了任务。稍等后沿用原请求体和原幂等键重试。另两张已有任务号，直接查进度。

### 先把每张图和它的用途对应起来

按 [Mavowow v1 接口文档](https://mavowow.com/zh/openapi/reference)，图片接口固定 `count=1`。每张图提交一次，共三次请求，各用一个独立的 `Idempotency-Key`。建议在服务端发送前保存 SKU、用途、幂等键和完整请求体，收到响应后再填入 `data.id`。即使响应乱序，也能按用途找回图片。

| 收到什么 | 下一步 |
|---|---|
| `201 Created` 和 `queued` | 保存任务号。按 `Location` 或任务号查询，等到 `succeeded` 再读 `output`。 |
| 提交超时或返回 `5xx`，没拿到任务号 | 退避后原样重试。若返回 `200 OK`，核对 `Idempotent-Replayed`，把原任务号填回书桌图那一行。 |
| `409 idempotency_key_reused` | 若原请求还在处理，稍后再试。若已换图或改了提示词，给新版本分配新键，保留旧记录。 |

### 模拟服务端已接收、客户端没收到回执

将下段保存为 `retry.py`，运行 `python3 retry.py`。示例用内存模拟提交，只返回状态码与模拟任务号。这里故意丢弃书桌图的第一次响应。

```python
import json

accepted = {}
def post(key, body):
    if key in accepted:
        original, task = accepted[key]
        return (200, task) if original == body else (409, None)
    task = f"t{len(accepted) + 1}"
    accepted[key] = (body, task)
    return 201, task

sku = "MUG7"
saved, ids = {}, {}
for shot in ("hero", "desk", "shelf"):
    body = json.dumps(dict(model="mock", mode="generate",
                           prompt=f"Blue mug, {shot} shot", count=1))
    saved[shot] = (f"run42-{sku}-{shot}", body)
    status, task = post(*saved[shot])
    if shot != "desk":  # drop the desk response
        ids[shot] = task

key, body = saved["desk"]
status, ids["desk"] = post(key, body)
assert status == 200 and ids == {"hero": "t1", "desk": "t2", "shelf": "t3"}
assert len(accepted) == 3
print(status, ids["desk"], len(accepted))

changed = body.replace("desk", "patio")
assert post(key, changed) == (409, None)
assert post(key + "-v2", changed) == (201, "t4")
```

输出应为 `200 t2 3`。**检查三张图仍只对应三个任务**，书桌图找回的是第二个任务。把书桌场景改为露台后，最后两条断言先验证旧键冲突，再验证新键能创建第四个任务。示例中的固定键仅供离线演示，每批新任务都要用新键。

接下来可运行[仓库里的离线示例](../README.zh-CN.md)，查看任务状态怎样变化。

Mavowow 发布 · 2026-12-16 核对 · AI 辅助编写。已运行本地模拟，未调用线上接口，未验证实际出图或计费。

## English

**Retry only the submission that timed out before you received a task ID.** Suppose you need a hero shot of a blue mug and two scenes, one on a desk and one on a shelf. The server may already have accepted the desk shot. Back off and resend its original body with the same idempotency key. Poll the other two tasks using their IDs.

### Track each shot by its intended use

The [Mavowow v1 API reference](https://mavowow.com/en/openapi/reference) fixes the image count at `count=1`. Send three separate requests with distinct `Idempotency-Key` values. We recommend saving the SKU, placement, key and full request body on your server before sending each request. Add `data.id` when the response arrives. That way, each file maps to the right placement even if responses arrive out of order.

| Response | Next step |
|---|---|
| `201 Created` and `queued` | Store the ID. Poll using `Location` or the task ID. Read `output` once the status is `succeeded`. |
| Timeout or `5xx` during submission, with no ID | Back off and retry unchanged. On `200 OK`, check `Idempotent-Replayed` and record the original task ID against the desk shot. |
| `409 idempotency_key_reused` | If the original request is still processing, try again later. If you changed the photo or prompt, use a new key for the revision and keep the old record. |

### Simulate a lost response after acceptance

Save the code as `retry.py` and run `python3 retry.py`. The in-memory simulation returns only a status code and a mock task ID. It deliberately discards the first response for the desk shot.

```python
import json

accepted = {}
def post(key, body):
    if key in accepted:
        original, task = accepted[key]
        return (200, task) if original == body else (409, None)
    task = f"t{len(accepted) + 1}"
    accepted[key] = (body, task)
    return 201, task

sku = "MUG7"
saved, ids = {}, {}
for shot in ("hero", "desk", "shelf"):
    body = json.dumps(dict(model="mock", mode="generate",
                           prompt=f"Blue mug, {shot} shot", count=1))
    saved[shot] = (f"run42-{sku}-{shot}", body)
    status, task = post(*saved[shot])
    if shot != "desk":  # drop the desk response
        ids[shot] = task

key, body = saved["desk"]
status, ids["desk"] = post(key, body)
assert status == 200 and ids == {"hero": "t1", "desk": "t2", "shelf": "t3"}
assert len(accepted) == 3
print(status, ids["desk"], len(accepted))

changed = body.replace("desk", "patio")
assert post(key, changed) == (409, None)
assert post(key + "-v2", changed) == (201, "t4")
```

Expect `200 t2 3`. **Check that the three shots still map to just three tasks.** The desk shot recovered the second task. After the scene changes to a patio, the last two assertions check for a conflict with the old key and confirm that a fresh key creates a fourth task. The fixed keys are for this offline example only. Use fresh keys for each new batch.

Next, run [the repository’s offline walkthrough](../README.md) to see how task status changes.

Published by Mavowow · Checked 2026-12-16 · Written with AI assistance. We ran the local simulation only. Live API behavior, image output and billing were not tested.
