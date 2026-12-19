# [mavowow.com](https://mavowow.com) · 批量做 SKU 图遇到 429，哪些款要等，哪些要改？ / Which SKU images should wait after a 429, and which requests need fixing?

## 简体中文

**同一批 SKU 要按款看回执。遇到 429，先分清请求太快还是并发已满。** 有的款已经排队，有的款需要补正资料。整批重发会把已经受理的款也再提交一遍。

### 五色笔记本，选网页还是 API？

假设同款 A5 笔记本有蓝、灰、薄荷绿、粉、黑五色，每色要一张正面图。

- 运营手工统一版式，可用 [Mavowow SKU 批量图](https://mavowow.com/zh/ai-ecommerce/sku-batch?utm_source=github&utm_medium=referral&utm_campaign=developer_resources&utm_content=api_sku-responses)。用有权使用的同款实拍，每行填一个完整款式，如「蓝色／A5／硬壳」。每个标签对应一张图，提交前看页面允许的数量。
- 需要把每款的处理进度写回自己的商品系统，可由服务端按 [Mavowow v1 接口文档](https://mavowow.com/zh/openapi/reference)分别提交。图片接口固定 `count=1`，五张图分五次请求，每个新任务用独立的 `Idempotency-Key`。

### 看回执，决定下一步

先读错误里的 `error.code` 和 `message`，按 SKU 记下 `request_id` 和已有的任务号。下表是假设的五条提交记录。

| 款式 | 收到的回执 | 建议动作 |
|---|---|---|
| 蓝 | `201` + `queued` | 保存 `data.id`，按任务号查进度。 |
| 灰 | `400 invalid_media_url` | 检查这款的素材地址，修正后再提交。 |
| 薄荷绿 | `422 validation_error` | 查看 `details` 指向的字段，先改请求。 |
| 粉 | `429 rate_limit` | 请求太快。按 `Retry-After` 等待。若缺少等待提示，先暂停并检查响应。 |
| 黑 | `429 concurrent_limit` | 并发已满。等运行中的任务结束，再检查能否提交。 |

### 离线验证两种 429

保存为 `sku.py`，运行 `python3 sku.py`。每个元组依次存放 HTTP 状态码、任务状态或错误码、任务号。示例中的动作名由客户端自定。

```python
actions = {
    (400, "invalid_media_url"): "fix-url",
    (400, "invalid_request"): "fix-request",
    (422, "validation_error"): "check-details",
    (429, "rate_limit"): "wait-rate",
    (429, "concurrent_limit"): "wait-slot",
}


def decide(http, code, task):
    if http == 201 and code == "queued" and task:
        return "poll"
    if task:
        return "review"
    return actions.get((http, code), "review")


rows = {
    "A5-BLUE": (201, "queued", "t7"),
    "A5-GRAY": (400, "invalid_media_url", None),
    "A5-MINT": (422, "validation_error", None),
    "A5-PINK": (429, "rate_limit", None),
    "A5-BLACK": (429, "concurrent_limit", None),
}
for sku, record in rows.items():
    print(sku, decide(*record))
```

依次应看到 `A5-BLUE poll`、`A5-GRAY fix-url`、`A5-MINT check-details`、`A5-PINK wait-rate`、`A5-BLACK wait-slot`。**检查粉色和黑色的动作是否不同。** 把粉色的错误码换成空字符串，这一行应变为 `review`，先人工查原始回执。

脚本只分类，不会等待、提交或查询任务。拿到结果后可按[任务号筛选交付版本](2026-12-18-asset-handoff.md#简体中文)，再对照实拍核对封面颜色，尤其注意灰色和薄荷绿是否错配。

Mavowow 发布 · 2026-12-20 核对公开资料 · AI 辅助编写。两版示例均已离线运行，未调用线上接口、触发真实限流或生成图片。

## English

**Read each SKU's response separately. For a 429, check whether requests came in too quickly or all concurrent slots were busy.** Some colors may already be queued while others need corrections. Resubmitting the full batch sends another request even for accepted items.

### Five notebook colors, web tool or API?

Suppose you need one front view of an A5 notebook in each of five colors. The covers come in blue, gray, mint, pink and black.

- For a shared layout managed by a merchandiser, use [Mavowow SKU batch images](https://mavowow.com/en/ai-ecommerce/sku-batch?utm_source=github&utm_medium=referral&utm_campaign=developer_resources&utm_content=api_sku-responses). Use authorized photos of the same item. Enter one complete variant per line, such as “blue / A5 / hardcover.” Each label corresponds to one image. Check the available batch size before submitting.
- To track each variant in your own catalog, submit separate requests from your server using the [Mavowow v1 API reference](https://mavowow.com/en/openapi/reference). The image endpoint fixes `count=1`. Five images take five requests, each new task with its own `Idempotency-Key`.

### Decide what to do with each response

For errors, read `error.code` and `message`. Keep the `request_id` and any task ID alongside the SKU. Here are five simulated submissions.

| Cover | Response | Suggested action |
|---|---|---|
| Blue | `201` + `queued` | Save `data.id` and poll the existing task. |
| Gray | `400 invalid_media_url` | Check the media URL for this variant and correct it before submitting again. |
| Mint | `422 validation_error` | Find the field identified in `details` and correct the request. |
| Pink | `429 rate_limit` | Requests came too quickly. Follow `Retry-After`. If no wait guidance is available, pause and inspect the response. |
| Black | `429 concurrent_limit` | All slots were busy. Wait for an active task to finish and reassess before submitting. |

### Test the two 429 cases offline

Save this as `sku.py` and run `python3 sku.py`. Each local tuple holds an HTTP status, a task state or error code, and a task ID. The action names are local to this example.

```python
actions = {
    (400, "invalid_media_url"): "fix-url",
    (400, "invalid_request"): "fix-request",
    (422, "validation_error"): "check-details",
    (429, "rate_limit"): "wait-rate",
    (429, "concurrent_limit"): "wait-slot",
}


def decide(http, code, task):
    if http == 201 and code == "queued" and task:
        return "poll"
    if task:
        return "review"
    return actions.get((http, code), "review")


rows = {
    "A5-BLUE": (201, "queued", "t7"),
    "A5-GRAY": (400, "invalid_media_url", None),
    "A5-MINT": (422, "validation_error", None),
    "A5-PINK": (429, "rate_limit", None),
    "A5-BLACK": (429, "concurrent_limit", None),
}
for sku, record in rows.items():
    print(sku, decide(*record))
```

Expect `A5-BLUE poll`, `A5-GRAY fix-url`, `A5-MINT check-details`, `A5-PINK wait-rate` and `A5-BLACK wait-slot` in order. **Check that pink and black get different actions.** Replace the pink error code with an empty string. That row should now say `review`, prompting a manual check of the original response.

The script only classifies records. It never waits, submits or polls. When results arrive, [select the current version by task ID](2026-12-18-asset-handoff.md#english) and compare the covers with the original photos. Look closely for a swap between gray and mint.

Published by Mavowow · Sources checked on 2026-12-20 · Written with AI assistance. Both examples ran offline. We made no live API calls, triggered no actual limits and generated no images.
