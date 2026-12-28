# [mavowow.com](https://mavowow.com) · 批量做商品套图，为什么主图和场景图用了同一个幂等键？ / Why did two shots in a product set get the same idempotency key?

## 简体中文

**在发出第一条请求前，把这批新任务的幂等键从存储中读回来，逐个比对原值，再查整批是否有重复。** 假设给胶带座 T17 做主图和桌面场景图。两个键都以 `T17:2026-12-29:R` 开头，末尾分别是 `:hero` 和 `:desk`。如果导入程序只留前 16 个字符，两个用途就无法区分了。

[Mavowow v1 接口参考](https://mavowow.com/zh/openapi/reference?utm_source=github&utm_medium=referral&utm_campaign=developer_resources&utm_content=api_key-truncation)规定图片生成固定 `count=1`。这两张图要分两次请求，各用独立的 `Idempotency-Key`。键长为 8–128 个字符，可用字母、数字、点、下划线、冒号和连字符。截短后的两个值都符合格式，单独检查任何一个都发现不了重复。

### 离线复现

将代码保存为 `keys.py`，运行 `python3 keys.py`。这里只检查新任务列表。示例限定为 ASCII 字母和数字及上述符号，切片模拟本地导入程序的错误。

```python
import re


def check(keys):
    if not keys or any(
        not isinstance(k, str) or not re.fullmatch(r"[A-Za-z0-9._:-]{8,128}", k)
        for k in keys
    ):
        return "invalid"
    return "duplicate" if len(set(keys)) < len(keys) else "ok"


prefix = "T17:2026-12-29:R"
planned = [prefix + ":hero", prefix + ":desk"]
stored = [k[:16] for k in planned]
print(planned == stored, check(planned), check(stored))
print(check(["ord72:01", "ord72:02"]), check(["ord72/01"]))
```

实际输出为两行，第一行是 `False ok duplicate`，第二行是 `ok invalid`。`False` 表示按相同图位顺序读回的列表发生变化。原键各有 21 个字符，写入后只剩相同的 16 个字符。另一组短编号各有 8 个字符，能通过检查。带斜杠的编号长度也够，但字符不合规。

### 怎么处理检查结果

- **写入前后不一致或发现重复**。暂停整批，查导入规则和字段长度。修好后重新写入，按图位比对原值。也可以预先分配短编号，保存编号与 SKU、用途的对应关系。收到响应后，把 `data.id` 填回对应行。
- **返回 `ok`**。代码只核对这份列表的格式和重复值。另查是否和历史任务共用了编号，多进程同时分配时建议用数据库唯一约束。
- **之前已经提交过**。同一请求超时或遇到 5xx，等一段时间后用原请求体和原键[重试该图](2026-12-16-retry-one-product-shot.md#简体中文)。更换照片或提示词创建新任务时要分配新键。若不清楚截短的键对应哪张图，先查提交记录。

Mavowow 发布 · 2026-12-29 核对公开 v1 文档 · AI 辅助编写。已离线运行示例，未连接数据库、调用线上接口或生成图片。

## English

**Before sending the first request, read back the keys for the new tasks, compare each with its original and check the batch for duplicates.** Suppose you need a hero shot and a desk scene for tape dispenser T17. Both keys start with `T17:2026-12-29:R`. One ends in `:hero`, the other in `:desk`. An importer that keeps only the first 16 characters loses the part that tells the shots apart.

The [Mavowow v1 reference](https://mavowow.com/en/openapi/reference?utm_source=github&utm_medium=referral&utm_campaign=developer_resources&utm_content=api_key-truncation) fixes image generation at `count=1`. Make two requests with distinct `Idempotency-Key` values. Each key must contain 8–128 characters drawn from letters, digits, periods, underscores, colons and hyphens. Each shortened value still passes a format check on its own.

### Reproduce the problem offline

Save the code as `keys.py` and run `python3 keys.py`. Use only new tasks as input. This example uses ASCII letters and digits plus the punctuation above. The slice simulates a faulty local import.

```python
import re


def check(keys):
    if not keys or any(
        not isinstance(k, str) or not re.fullmatch(r"[A-Za-z0-9._:-]{8,128}", k)
        for k in keys
    ):
        return "invalid"
    return "duplicate" if len(set(keys)) < len(keys) else "ok"


prefix = "T17:2026-12-29:R"
planned = [prefix + ":hero", prefix + ":desk"]
stored = [k[:16] for k in planned]
print(planned == stored, check(planned), check(stored))
print(check(["ord72:01", "ord72:02"]), check(["ord72/01"]))
```

The first line printed `False ok duplicate` and the second printed `ok invalid`. With both lists in the same shot order, `False` flags a change during storage. Each original key has 21 characters. After the simulated import, both contain the same 16 characters. The two short IDs pass at exactly 8 characters each. The ID with a slash is long enough but contains a disallowed character.

### Act on the result

- **A value changed or two keys match.** Hold the batch and inspect the import rules and field length. Fix the storage issue, write the records again and compare each key with its original by shot. Another option is to assign short IDs in advance and map them to the SKU and intended use. Store each returned `data.id` on its matching row.
- **The result is `ok`.** This code checks only format and duplicates within the supplied list. Check previous assignments separately. For concurrent writers, consider a database uniqueness constraint.
- **A request already went out.** After a timeout or 5xx, back off and [retry that shot](2026-12-16-retry-one-product-shot.md#english) with the same body and key. Assign a fresh key when creating a task with a different photo or prompt. If you cannot tell which shot used a shortened key, check the submission log first.

Published by Mavowow · Public v1 reference checked 2026-12-29 · Written with AI assistance. We ran this example offline without connecting to a database, calling the live API or generating images.
