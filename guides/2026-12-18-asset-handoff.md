# [mavowow.com](https://mavowow.com) · 商品图任务乱序完成，怎样避免交付旧版？ / How to keep the right product images when tasks finish out of order

## 简体中文

**先按 SKU 和图片用途查当前任务号，再看这条任务的结果。** 假设藏蓝色棒球帽换了主图，旧任务 `t1` 比新版 `t4` 更晚完成。若按最后收到的文件覆盖主图，旧版就会重新出现。

### 从任务查询到待转存清单

按 [Mavowow v1 接口文档](https://mavowow.com/zh/openapi/reference)，把返回的 `data.id` 与 SKU、图片用途关联。收到 `201 Created` 和 `queued` 时，任务还在排队。用 `GET /openapi/v1/tasks/{task_id}` 查询，状态为 `succeeded` 后从 `output` 读取文件地址。

建议把原图和参考图单独保留。每个交付位置只指定一个当前任务号，重新选定版本时更新这条记录。即使新版暂时取不到，也不要自动用旧图补位。

### 离线核对两种帽色

将代码保存为 `handoff.py`，运行 `python3 handoff.py`。`current` 是本地选版表，`results` 为每个任务保留一次查询快照。`has_url` 是客户端能否从输出中读到文件地址的标记。表结构和布尔标记均为本地模拟约定。

```python
def handoff(current, results):
    ready = []
    for (sku, use), task in current.items():
        status, has_url = results.get(task, (None, False))
        if status == "succeeded" and has_url is True:
            ready.append((sku, use, task))
    return ready


current = {
    ("CAP-NAVY", "hero"): "t4",
    ("CAP-NAVY", "detail"): "t2",
    ("CAP-SAND", "hero"): "t3",
}
results = {
    "t4": ("succeeded", True),
    "t3": ("failed", False),
    "t2": ("succeeded", False),
    "t1": ("succeeded", True),
}
expected = [("CAP-NAVY", "hero", "t4")]
assert handoff(current, results) == expected
assert handoff(current, dict(reversed(results.items()))) == expected
print(handoff(current, results))
```

应输出 `[('CAP-NAVY', 'hero', 't4')]`。**倒转结果顺序后，清单仍应只有新版主图。**

| 记录 | 建议处理 |
|---|---|
| 藏蓝主图 `t4` | 转存后，人工对照实拍检查帽色和正面绣标。 |
| 藏蓝细节图 `t2` | 模拟输出缺少地址。核对原始响应及地址提取逻辑，确认前暂缓交付。 |
| 沙色主图 `t3` | 任务失败。保留任务号排查，沙色主图仍记为缺图。 |
| 藏蓝旧主图 `t1` | 保留历史记录，跳过本次转存。 |

脚本只筛选待转存项，无法确认文件可下载或图中商品正确。如果提交超时且没拿到任务号，先看[单张图片的重试示例](2026-12-16-retry-one-product-shot.md#简体中文)。

Mavowow 发布 · 资料核对 2026-12-18 · AI 辅助编写。已核对公开接口文档并运行离线示例。未使用密钥，未调用线上接口或下载文件。

## English

**Look up the current task ID for each SKU and image placement before checking the result.** Suppose a navy baseball cap gets a new hero shot. The older task `t1` finishes after its replacement `t4`. Saving every arriving file over the same hero image would bring back the old version.

### From a task lookup to a transfer list

The [Mavowow v1 API reference](https://mavowow.com/en/openapi/reference) explains how to link each returned `data.id` to a SKU and placement. A response of `201 Created` with `queued` means the task is waiting to run. Poll `GET /openapi/v1/tasks/{task_id}`. Once the status is `succeeded`, read the file URL from `output`.

Keep original and reference photos separate. We recommend designating one current task ID per placement and updating it when you select a replacement. If the new image is unavailable, leave its slot open instead of silently restoring the old file.

### Check two cap colors offline

Save the code as `handoff.py` and run `python3 handoff.py`. The local `current` map records the selected versions. Each entry in `results` represents one query snapshot per task. The client sets `has_url` to indicate whether it could extract a file URL from the output. The record layout and Boolean flag are local conventions for this simulation.

```python
def handoff(current, results):
    ready = []
    for (sku, use), task in current.items():
        status, has_url = results.get(task, (None, False))
        if status == "succeeded" and has_url is True:
            ready.append((sku, use, task))
    return ready


current = {
    ("CAP-NAVY", "hero"): "t4",
    ("CAP-NAVY", "detail"): "t2",
    ("CAP-SAND", "hero"): "t3",
}
results = {
    "t4": ("succeeded", True),
    "t3": ("failed", False),
    "t2": ("succeeded", False),
    "t1": ("succeeded", True),
}
expected = [("CAP-NAVY", "hero", "t4")]
assert handoff(current, results) == expected
assert handoff(current, dict(reversed(results.items()))) == expected
print(handoff(current, results))
```

Expect `[('CAP-NAVY', 'hero', 't4')]`. **Reversing the result order should still leave only the new hero shot on the list.**

| Record | Suggested action |
|---|---|
| Navy hero `t4` | Save the file, then compare the cap color and front embroidery with the product photo. |
| Navy detail `t2` | The mock record lacks a URL. Inspect the raw response and URL extraction logic before releasing the file. |
| Sand hero `t3` | The task failed. Keep its ID for investigation and flag the missing shot. |
| Old navy hero `t1` | Keep the history and skip this transfer. |

The script only selects candidates for transfer. It cannot verify that a file is downloadable or that the product looks correct. If a submission timed out before you received an ID, see [how to retry one shot](2026-12-16-retry-one-product-shot.md#english).

Published by Mavowow · Sources checked 2026-12-18 · Written with AI assistance. We checked the public API reference and ran the offline example. No authentication, live API calls or downloads were performed.
