# [mavowow.com](https://mavowow.com) · 交接商品图时查任务返回 404，要重新生成吗？ / Should you regenerate a product image after a task lookup returns 404?

## 简体中文

**先核对任务号和所属账户，暂缓重新生成。** 如果单个任务查询返回 `404 task_not_found`，仅凭这次查询无法断定商品图已丢失。先把这张图标为待核，别用同款的另一张图顶替。

按 [Mavowow v1 的任务查询和错误处理说明](https://mavowow.com/zh/openapi/reference?utm_source=github&utm_medium=referral&utm_campaign=developer_resources&utm_content=api_task-lookup)，用创建回执里的 `data.id` 填入 `GET /openapi/v1/tasks/{task_id}`。这个接口查询当前账户的任务。错误回执中的 `request_id` 用于排查那次请求，不能拿来替换任务号。

### 从行李牌背面图的交接单查起

假设同一款行李牌 `TAG-7` 有正面图和背面图。按 SKU 和用途找到原始记录。正面图任务号是 `31`，背面图任务号是 `32`，都由账户 `east` 创建。上一次查询出错时，交接人还抄下了请求号 `72`。

要找背面图，就把这次查询路径末尾的值与 `32` 逐字比较，再对照服务端的账户记录。以下是六种独立的模拟排查情形。数字都是虚构的字符串，账户别名和处理标签只用于本地交接。

| 查询值 | 查询账户 | 本地结果 | 下一步 |
| --- | --- | --- | --- |
| `72` | `east` | `request-id` | 这个值与上次错误的请求号相同。回到背面图的创建回执取号。 |
| `31` | `east` | `task-id` | 查到了正面图的编号，改用背面图编号。 |
| `32` | `west` | `account` | 让有权限的同事核对原账户的查询配置。 |
| `72` | `west` | `request-id+account` | 两项都要核对。只修正编号还不够。 |
| `32` | 未记录 | `records` | 先补查服务端日志。 |
| `32` | `east` | `support` | 本地两项一致，保留这次 404 的请求号，联系支持。 |

### 离线复核

保存为 `lookup.py`，运行 `python3 lookup.py`。每个元组依次是查询值和查询账户。输出应与表中六行的本地结果顺序一致。

```python
task, owner, prior_request = "32", "east", "72"


def check(value, account):
    if not all(isinstance(s, str) and s.strip()
               for s in (task, owner, value, account)):
        return "records"
    issues = []
    if value != task:
        issues.append("request-id" if value == prior_request else "task-id")
    if account != owner:
        issues.append("account")
    return "+".join(issues) or "support"


rows = [("72", "east"), ("31", "east"), ("32", "west"),
        ("72", "west"), ("32", None), ("32", "east")]
for row in rows:
    print(check(*row))
```

**检查第四行是否同时列出两项差异。** 脚本只比对本地记录，无法查明服务端返回 404 的原因。即使误填的正面图编号能查到结果，也不能交作背面图。这里讨论的是任务查询，下载图片地址时遇到的 404 要另查。

联系支持时提供原任务号和本次错误的 `request_id`，不要附上 API 密钥。恢复查询后，等任务状态为 `succeeded`，再从 `output` 取地址并转存。按[交接清单核对当前版本](2026-12-18-asset-handoff.md#简体中文)，打开文件对照实拍，确认能看到背面的信息卡插口。

Mavowow 发布 · 2026-12-31 核对公开 v1 文档 · AI 辅助编写。已离线运行六组模拟输入，未调用线上接口、复现真实 404 或生成图片。

## English

**Check the task ID and the account that created the task before requesting another image.** A single `404 task_not_found` on a task lookup cannot tell you whether the image is lost. Flag that view for review and keep the other views in their own slots.

The [Mavowow v1 reference for tasks and errors](https://mavowow.com/en/openapi/reference?utm_source=github&utm_medium=referral&utm_campaign=developer_resources&utm_content=api_task-lookup) describes how to use `data.id` from the creation response in `GET /openapi/v1/tasks/{task_id}`. The endpoint looks up a task for the current account. Keep the `request_id` from an error for troubleshooting that request. It cannot stand in for the task ID.

### Trace the back view of a luggage tag

Suppose you need the back of `TAG-7`. Look up the original record by SKU and intended view. The front has task ID `31` and the back has task ID `32`. The account labeled `east` created both. A colleague also recorded request ID `72` from a previous failed lookup.

Compare the last segment of the lookup path with `32` character for character. Then check which account your server used. These six independent examples use fictional strings for IDs. The account labels and decisions belong to the local handoff sheet.

| Lookup value | Account used | Local result | Next step |
| --- | --- | --- | --- |
| `72` | `east` | `request-id` | This matches the previous error’s request ID. Get the task ID from the creation response for the back view. |
| `31` | `east` | `task-id` | This ID belongs to the front. Use the ID for the back. |
| `32` | `west` | `account` | Ask an authorized colleague to check the lookup configuration for the original account. |
| `72` | `west` | `request-id+account` | Check both entries. Correcting the ID alone leaves an account mismatch. |
| `32` | Unknown | `records` | Recover the missing account information from server logs first. |
| `32` | `east` | `support` | Both entries match. Save the request ID from this 404 and contact support. |

### Run the check offline

Save this as `lookup.py` and run `python3 lookup.py`. Each pair contains the lookup value followed by the account used. The six outputs should match the local results in table order.

```python
task, owner, prior_request = "32", "east", "72"


def check(value, account):
    if not all(isinstance(s, str) and s.strip()
               for s in (task, owner, value, account)):
        return "records"
    issues = []
    if value != task:
        issues.append("request-id" if value == prior_request else "task-id")
    if account != owner:
        issues.append("account")
    return "+".join(issues) or "support"


rows = [("72", "east"), ("31", "east"), ("32", "west"),
        ("72", "west"), ("32", None), ("32", "east")]
for row in rows:
    print(check(*row))
```

**Check that row four flags both discrepancies.** This script compares local records only. It cannot establish why the server returned 404. Even if the front task resolves, its image cannot fill the back slot. A 404 while downloading an image requires a separate investigation.

Give support the original task ID and the `request_id` from the current error. Leave out the API key. Once lookup works and the task reaches `succeeded`, read the URL from `output` and save the file. [Check the selected version](2026-12-18-asset-handoff.md#english), open the file and compare it with the product photo. The opening for the information card should be visible on the back.

Published by Mavowow · Public v1 reference checked 2026-12-31 · Written with AI assistance. We ran six simulated cases offline without calling the live API, reproducing a live 404 or generating images.
