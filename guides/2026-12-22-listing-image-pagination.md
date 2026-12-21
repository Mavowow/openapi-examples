# [mavowow.com](https://mavowow.com) · 上架要三张商品图，查到三条成功记录就齐了吗？ / Do three successful tasks cover all three listing photos?

## 简体中文

**按交付单核对任务号。** 如果手里只有三个任务号，直接逐个查就行。若系统已经在分页读取多款商品的成功记录，就从各页找出本单的任务号，去重后再查缺项。首页恰好有三条记录，其中一条可能属于别的商品。

### 给笔袋的三张图对账

假设灰色笔袋 `P10` 只卖一只，有一个拉头，笔另售。交付单上有正面主图 `H`、拉头特写 `Z` 和书桌场景图 `D`。这三个字母代表示例任务号，`X` 属于另一款。

依据 [Mavowow v1 任务查询文档](https://mavowow.com/zh/openapi/reference#tasks)，建议在服务端这样核对。

1. 创建图片任务时，把返回的 `data.id` 和货号、图片用途一起保存在本地。
2. 读取 `GET /openapi/v1/tasks` 时，用 `type=image` 和 `status=succeeded` 筛选已完成的图片任务。`limit` 控制每页条数。保持筛选条件不变，下一页的 `cursor` 用上一页返回的游标。
3. 成功列表里没找到的任务，先记为「状态未知」。用 `GET /openapi/v1/tasks/{task_id}` 逐个查询。任务可能还在排队或生成中。查到 `succeeded` 后，从 `output` 读取图片地址。

### 离线演练

保存为 `pages.py`，运行 `python3 pages.py`。脚本只处理模拟的成功记录。字典用本页游标查找一对值，分别是任务号列表和下一页游标。`None` 作键代表首页，作下一页游标代表结束。这些都是本地约定。接入时要按实际响应解析游标和结束条件。

```python
wanted = {"H", "Z", "D"}


def check(pages):
    cursor = None
    seen = set()
    found = set()
    while True:
        if cursor in seen or cursor not in pages:
            return "interrupted", sorted(wanted - found)
        seen.add(cursor)
        ids, cursor = pages[cursor]
        found.update(wanted.intersection(ids))
        if cursor is None:
            return "end", sorted(wanted - found)


first = (["H", "Z", "X"], "p2")
for second in [(["Z", "D"], None), (["Z"], None), (["Z"], "p2")]:
    print(check({None: first, "p2": second}))
```

| 实际输出 | 怎么读 |
| --- | --- |
| `('end', [])` | 第二页补齐了书桌图。另一款的 `X` 和重复的 `Z` 都没增加本单的张数。 |
| `('end', ['D'])` | 已翻到末页，书桌图状态仍然未知。按任务号查进度。 |
| `('interrupted', ['D'])` | 第二页又指回自己。停止翻页，检查游标处理，再单查书桌图。 |

复核时，把第一组的第二页改成 `(["Z", "X"], None)`。第二页仍有两条记录，结果应变成 `('end', ['D'])`。**不要因为成功列表里少了一项就重新提交。**

### 交图前再看一次实物

脚本只检查任务号是否出现过，无法验证文件内容。参考[商品套图的上架检查](https://mavowow.com/zh/ai-ecommerce/product-suite?utm_source=github&utm_medium=referral&utm_campaign=developer_resources&utm_content=api_listing-image-pagination)，取回文件后逐张对照有权使用的实拍。确认主图只有一只灰色笔袋，特写只有一个拉头。若书桌图把笔摆成随附套装，先退回场景图。遇到同一用途有多个版本，可接着看[如何选定交付版本](2026-12-18-asset-handoff.md#简体中文)。

Mavowow 发布 · 资料核对 2026-12-22 · AI 辅助编写。已核对公开资料，离线运行示例及改动用例。未调用线上接口，未生成、下载或审看图片。

## English

**Match task IDs to the shots on the delivery list.** For just three known IDs, look up each task directly. If your system already reads pages of successful tasks across several products, collect the IDs for this listing across pages, remove duplicates and follow up on any gaps. Three rows on the first page could include a photo for another product.

### Check the three shots for a pencil case

Suppose SKU `P10` includes one gray pencil case with one zipper pull. Pens are sold separately. The delivery list calls for a front view `H`, a zipper pull close-up `Z` and a desk scene `D`. The letters stand in for task IDs. Task `X` belongs to another product.

The [Mavowow v1 task reference](https://mavowow.com/en/openapi/reference#tasks) describes both lookups. Here is a suggested server-side workflow.

1. When you create an image task, save the returned `data.id` alongside the SKU and the purpose of the shot in your own records.
2. For `GET /openapi/v1/tasks`, use `type=image` and `status=succeeded` to select successful image tasks. Set the page size with `limit`. Keep the filters unchanged and pass the cursor from the previous page as `cursor` on the next request.
3. Mark any IDs missing from the filtered list as unconfirmed. Check each with `GET /openapi/v1/tasks/{task_id}`. A task might still be queued or processing. Once it has succeeded, read the image URL from `output`.

### Run the offline example

Save this as `pages.py` and run `python3 pages.py`. The script uses simulated successful tasks. Each dictionary key is a page cursor. Its value pairs a list of task IDs with the cursor for the next page. In this local example, `None` as a key means the first page and `None` as the next cursor means the end. Check the actual response when implementing cursor parsing and the end condition.

```python
wanted = {"H", "Z", "D"}


def check(pages):
    cursor = None
    seen = set()
    found = set()
    while True:
        if cursor in seen or cursor not in pages:
            return "interrupted", sorted(wanted - found)
        seen.add(cursor)
        ids, cursor = pages[cursor]
        found.update(wanted.intersection(ids))
        if cursor is None:
            return "end", sorted(wanted - found)


first = (["H", "Z", "X"], "p2")
for second in [(["Z", "D"], None), (["Z"], None), (["Z"], "p2")]:
    print(check({None: first, "p2": second}))
```

| Observed output | How to interpret it |
| --- | --- |
| `('end', [])` | Page two supplies the desk scene. The unrelated `X` and the duplicate `Z` add nothing to the count. |
| `('end', ['D'])` | The last page leaves the desk scene unconfirmed. Check its task ID. |
| `('interrupted', ['D'])` | Page two points back to itself. Stop paging, check the cursor logic and look up the desk scene separately. |

To check the count, change the first case’s second page to `(["Z", "X"], None)`. The page still has two rows, but the result should change to `('end', ['D'])`. **A missing row in the success list alone is no reason to resubmit a task.**

### Compare the files with the product

The script checks only whether an ID appeared. It cannot verify file contents. Follow the [product image set review guidance](https://mavowow.com/en/ai-ecommerce/product-suite?utm_source=github&utm_medium=referral&utm_campaign=developer_resources&utm_content=api_listing-image-pagination) and compare each retrieved file with a product photo you have permission to use. Look for one gray case in the front view and one zipper pull in the close-up. Send the desk scene back for revision if it makes the pens look like part of the set. If several versions exist for one shot, see [how to choose the version to deliver](2026-12-18-asset-handoff.md#english).

Published by Mavowow · Sources checked 2026-12-22 · Written with AI assistance. We checked the public documentation and ran the example and its variation offline. No live API requests were made and no images were generated, downloaded or reviewed.
