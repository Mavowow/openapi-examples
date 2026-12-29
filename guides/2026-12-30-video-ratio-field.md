# [mavowow.com](https://mavowow.com) · 拍竖版商品短片，换模型时该用 ratio 还是 aspect_ratio？ / Should a vertical product video use ratio or aspect_ratio after a model change?

## 简体中文

**换模型后先查新模型支持的字段，再从交付单重新填入画幅。** 假设要拍一段 9:16 的落地衣帽架短片，顶钩和底座都要留在画面里。原请求用 `ratio`，新模板用 `aspect_ratio`。直接合并两个模板，即使两个值都是 9:16，旧字段也还在。

### 先核对两件事

1. **比例可选吗？** 在服务端查 `GET /openapi/v1/models`，按目标模型 ID 查支持的比例。找不到 9:16 就暂停，和剪辑师确认能否换模型或调整交付要求。
2. **比例填在哪里？** 对照 [Mavowow v1 接口参考](https://mavowow.com/zh/openapi/reference?utm_source=github&utm_medium=referral&utm_campaign=developer_resources&utm_content=api_video-ratio-field)里 `POST /openapi/v1/videos/generations` 的字段说明。画幅是可选项，具体用 `ratio` 还是 `aspect_ratio` 取决于模型。本例的竖版工单要求显式写一个字段。即使资料列出两种写法，也先选定一种，不假设接口会优先读取哪一个。

### 离线检查换模型前后的草稿

假设两个演示模型都支持 9:16。下表中的字段约定由代码里的 `fields` 定义。模型名与映射均为虚构，代码只检查请求片段。保存为 `frame_ratio.py`，运行 `python3 frame_ratio.py`。

```python
fields = {"demo-a": "ratio", "demo-b": "aspect_ratio"}


def check(job):
    field = fields.get(job.get("model"))
    if not field:
        return "verify"
    present = {"ratio", "aspect_ratio"}.intersection(job)
    if not present:
        return "missing"
    if len(present) == 2:
        return "both"
    if field not in present:
        return "field"
    return "ok" if job[field] == "9:16" else "value"


old = dict(model="demo-a", ratio="9:16")
new = dict(model="demo-b", aspect_ratio="9:16")
for job in [old, dict(old, model="demo-b"), {**old, **new}, new,
            dict(model="demo-b"), dict(new, aspect_ratio="16:9"),
            dict(new, model="unknown")]:
    print(check(job))
```

| 输入变化 | 实际输出 | 处理办法 |
| --- | --- | --- |
| 原稿 A | `ok` | 保留为对照。 |
| 只把模型改为 B | `field` | 比例值对了，字段名仍是 A 用的。 |
| 把 B 的模板合并到 A | `both` | 移除两个比例字段，按 B 的约定重新填写。 |
| 单独使用 B 的新稿 | `ok` | 继续检查其他请求字段。 |
| B 未填比例 | `missing` | 从交付单补回 9:16。 |
| B 填成 16:9 | `value` | 核对宽高顺序，改回竖版。 |
| 未登记的模型 | `verify` | 查清字段约定后再更新本地映射。 |

**对照第三行和第四行，检查最终发出的字段名。** 如果先修好了模板，后面又合并了一次默认配置，旧字段还会回来。建议把检查放在所有配置合并之后、发送之前。

`ok` 只表示通过本地画幅检查。完整请求还要核对模型、视频模式和提示词。从获授权的商品照片起镜时，再做[首帧检查](2026-12-17-product-video-first-frame.md#简体中文)。交付前在剪辑软件的 9:16 时间线上播放整段，若移动镜头时切掉顶钩或底座，就退回调整取景。

Mavowow 发布 · 2026-12-30 核对公开 v1 文档 · AI 辅助编写。已离线运行七组输入，未调用线上 API、查询实时模型配置或生成视频。

## English

**Check which field the new model supports, then set the aspect ratio again from the brief.** Suppose a 9:16 clip must keep both the top hook and the base of a freestanding coat rack in view. The old request uses `ratio` and the new template uses `aspect_ratio`. Merging the templates leaves the old field in place even when both values are 9:16.

### Check the value and the field name separately

1. **Can the model produce the requested format?** Call `GET /openapi/v1/models` from your server and look up the supported ratios for the target model ID. If 9:16 is missing, pause and ask the editor whether to switch models or revise the brief.
2. **Which field takes that value?** Check `POST /openapi/v1/videos/generations` in the [Mavowow v1 reference](https://mavowow.com/en/openapi/reference?utm_source=github&utm_medium=referral&utm_campaign=developer_resources&utm_content=api_video-ratio-field). The video aspect ratio is optional. The model determines whether to use `ratio` or `aspect_ratio`. This example requires one explicit field for a portrait deliverable. Even if both names are documented for a model, choose one without assuming either takes precedence.

### Check the drafts offline

Assume both demo models support 9:16. The table below follows the local policy in `fields`. The model names and mapping are fictional. This code inspects request fragments only. Save it as `frame_ratio.py` and run `python3 frame_ratio.py`.

```python
fields = {"demo-a": "ratio", "demo-b": "aspect_ratio"}


def check(job):
    field = fields.get(job.get("model"))
    if not field:
        return "verify"
    present = {"ratio", "aspect_ratio"}.intersection(job)
    if not present:
        return "missing"
    if len(present) == 2:
        return "both"
    if field not in present:
        return "field"
    return "ok" if job[field] == "9:16" else "value"


old = dict(model="demo-a", ratio="9:16")
new = dict(model="demo-b", aspect_ratio="9:16")
for job in [old, dict(old, model="demo-b"), {**old, **new}, new,
            dict(model="demo-b"), dict(new, aspect_ratio="16:9"),
            dict(new, model="unknown")]:
    print(check(job))
```

| Change | Observed output | What to do |
| --- | --- | --- |
| Original A draft | `ok` | Keep it as a baseline. |
| Change only the model to B | `field` | The value is right, but the field still belongs to A. |
| Merge B’s template into A | `both` | Remove both ratio fields and rebuild the setting for B. |
| Use the fresh B draft on its own | `ok` | Continue checking the other fields. |
| Omit the ratio for B | `missing` | Restore 9:16 from the brief. |
| Set B to 16:9 | `value` | Check the width and height order and restore portrait orientation. |
| Switch to an unlisted model | `verify` | Verify the field name before updating the local mapping. |

**Compare the third and fourth rows and inspect the final outgoing field names.** A later merge with default settings can bring the old field back even after you fix the template. Run the check after all merges and before sending.

`ok` covers only this local aspect ratio check. A full request also needs a model, a supported video mode and a prompt. For a clip starting with an authorized product photo, run the [first-frame checks](2026-12-17-product-video-first-frame.md#english) too. Before delivery, play the entire clip on a 9:16 editing timeline. If the camera move cuts off the top hook or base, return the shot for reframing.

Published by Mavowow · Public v1 reference checked 2026-12-30 · Written with AI assistance. We ran seven cases offline without calling the live API, querying current model settings or generating video.
