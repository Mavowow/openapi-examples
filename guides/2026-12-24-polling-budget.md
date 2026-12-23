# [mavowow.com](https://mavowow.com) · 批量做商品套图，12 个任务每 6 秒查一次会超限吗？ / Can you poll 12 product image tasks every 6 seconds?

## 简体中文

**先把同一账户下的任务查询加在一起。** 假设四款餐垫各做主图、织纹特写和餐桌场景图，12 个任务都还要跟踪。每个任务每 6 秒查一次，逐个查询这 12 个任务就会用满每分钟 120 次。运营看板再读两页任务列表，合计就到了 122 次。

### 一张图和一次查询怎么数？

按 [Mavowow v1 接口参考](https://mavowow.com/zh/openapi/reference#tasks)，公开图片接口固定 `count=1`。把每次返回的 `data.id` 记在对应的 SKU 和用途旁。下表只算拿到任务号以后的读取请求。

| 读什么 | 本例的计数方式 |
| --- | --- |
| `GET /openapi/v1/tasks/{task_id}` | 查一个任务号记一次。两台服务器各查同一个号一次，仍要记两次。 |
| `GET /openapi/v1/tasks` | 每请求一页记一次。将上一页返回的游标作为 `cursor` 请求下一页，另算一次。 |

文档给出的任务读取上限是**每个账户每分钟 120 次**。下面把两种读取合并估算。假设服务器已统一分配查询，每个任务只有一个地方负责轮询，看板在任意 60 秒内最多读两页，没有其他读取。

### 用 Python 算一次上界

保存为 `poll_budget.py`，运行 `python3 poll_budget.py`。本地按左闭右开的 60 秒区间计算，间隔用正整数秒。每个任务间隔至少 8 秒时，区间内仍可能查 8 次，从第 0 秒一直到第 56 秒。直接用平均数 7.5 会漏算。

```python
def plan(tasks, seconds, other_reads):
    if seconds <= 0 or min(tasks, other_reads) < 0:
        raise ValueError("invalid polling plan")
    rounds = (60 + seconds - 1) // seconds
    reads = tasks * rounds + other_reads
    return reads, "within" if reads <= 120 else "over"


for case in [(12, 6, 2), (12, 8, 2), (15, 8, 2)]:
    print(case, *plan(*case))
```

应依次得到 `122 over`、`98 within`、`122 over`。试着加上第五款餐垫的三张图。即使仍隔 8 秒查，15 个任务加看板也可能超限。把间隔改为 10 秒再跑，`(15, 10, 2)` 得到 `92 within`。

### 哪些图还需要查？

建议在服务端错开查询时间，记录实际发出的每次读取，包括重试。只为 `queued` 和 `processing` 继续安排常规轮询。若收到 `429 rate_limit`，按 `Retry-After` 等待，重新计算余量，别重新提交出图。若要按整批核对遗漏，可接着看[用任务列表对照交付单](2026-12-22-listing-image-pagination.md#简体中文)。

`within` 只说明这组假设下的读取次数在上限内。脚本没有模拟服务端计时或突发请求。任务中途换批、多个进程重复查询或看板多翻页时，按实际请求重新核算。取回文件后，按[商品套图检查建议](https://mavowow.com/zh/ai-ecommerce/product-suite?utm_source=github&utm_medium=referral&utm_campaign=developer_resources&utm_content=api_polling-budget)对照实拍，逐款核对织纹和每包件数。

Mavowow 发布 · 资料核对 2026-12-24 · AI 辅助编写。已核对公开文档并离线运行算例。餐垫和查询负载均为假设，未调用线上接口或生成图片。

## English

**Count task reads across the whole account.** Suppose four placemat styles each need a hero shot, a close-up of the weave and a dining table scene. If all 12 tasks still need tracking, checking each one every 6 seconds uses all 120 reads per minute. A dashboard fetching two pages of tasks brings the total to 122.

### What counts as a read?

The [Mavowow v1 reference](https://mavowow.com/en/openapi/reference#tasks) fixes the public image endpoint at `count=1`. Record each returned `data.id` alongside the SKU and shot type. Start counting reads once you have the task IDs.

| Request | How this example counts it |
| --- | --- |
| `GET /openapi/v1/tasks/{task_id}` | One lookup of one ID counts once. If two servers each look up the same ID, count both reads. |
| `GET /openapi/v1/tasks` | Count one request per page. Pass the previous page’s cursor in `cursor` to fetch another page and count one more read. |

The documented limit is **120 task reads per account per minute**. This estimate combines both types of reads. Assume each task has a single polling owner, the dashboard fetches at most two pages in any 60 seconds and nothing else reads tasks.

### Calculate an upper bound in Python

Save this as `poll_budget.py` and run `python3 poll_budget.py`. Use positive whole seconds for the interval. The example counts a 60-second window including its start and excluding its end. Even with at least 8 seconds between checks, one task can get 8 reads from second 0 through second 56. Using the average of 7.5 would undercount that window.

```python
def plan(tasks, seconds, other_reads):
    if seconds <= 0 or min(tasks, other_reads) < 0:
        raise ValueError("invalid polling plan")
    rounds = (60 + seconds - 1) // seconds
    reads = tasks * rounds + other_reads
    return reads, "within" if reads <= 120 else "over"


for case in [(12, 6, 2), (12, 8, 2), (15, 8, 2)]:
    print(case, *plan(*case))
```

Expect `122 over`, `98 within` and `122 over`, in order. The last case adds three shots for a fifth placemat. At 15 tasks, even an 8-second interval can exceed the limit once you include the dashboard. Try a 10-second interval instead. Running `(15, 10, 2)` gives `92 within`.

### Which shots still need polling?

Stagger requests on the server and log every read sent, including retries. Keep routine polling for `queued` and `processing` tasks only. On `429 rate_limit`, observe `Retry-After` and recalculate the remaining capacity. Avoid submitting the image job again. To check a whole batch for missing shots, [match the task list to your delivery sheet](2026-12-22-listing-image-pagination.md#english).

`within` applies only to the read count under these assumptions. The script does not simulate server timing or bursts. If jobs turn over mid-window, workers duplicate reads or the dashboard fetches extra pages, recalculate using actual requests. After downloading the files, follow the [product image set review guidance](https://mavowow.com/en/ai-ecommerce/product-suite?utm_source=github&utm_medium=referral&utm_campaign=developer_resources&utm_content=api_polling-budget) and compare the weave and pack count for each style with the source photos.

Published by Mavowow · Sources checked 2026-12-24 · AI-assisted writing. We checked the public documentation and ran the calculations offline. The placemats and workload are hypothetical. No live API calls or image generation were involved.
