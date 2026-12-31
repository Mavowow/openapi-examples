# [mavowow.com](https://mavowow.com) · AI 生图提示词够长，三格碟怎么写成了两格？ / How can a long AI prompt turn three compartments into two?

## 简体中文

**先把隔棱数和格数分开，再检查模板填完后准备发送的文字。** 一只长方形蘸料碟有两道平行隔棱，分成左、中、右三格。把「隔棱数」填进「格数」，就会写出「保留两道隔棱和两个空着的格子」。只查字数就会放过这句错话。

按 [Mavowow v1 图片接口文档](https://mavowow.com/zh/openapi/reference?utm_source=github&utm_medium=referral&utm_campaign=developer_resources&utm_content=api_dish-prompt)，`POST /openapi/v1/images/generations` 的 `prompt` 必填，至少有 3 个非空白字符。要给实拍换场景，选支持编辑的模型，设 `mode=edit`，在 `image_urls` 里传入模型可访问的公网 HTTPS 图片地址。在提示词里写清场景和要保留的商品特征。

### 把实拍上的两个数带到最终文案

假设下面这款白碟的俯拍图已获准公开使用。两道隔棱都从一侧内壁连到对面的内壁。编辑对照实拍核准了这条要求。

> 橡木桌面上放一只白碟，从正上方拍。保留两道隔棱和三个空着的格子。

让编辑独立保存核准稿。若核准稿和待发稿都从同一个有误的模板生成，比较两者时会漏掉错误。下面两版示例共用同一份英文核准稿，方便逐字复核。

### 提交前离线检查

把代码保存为 `dish.py`，运行 `python3 dish.py`。`wrong` 模拟把隔棱数填了两次。每行输出一个本地判断，按表格顺序核对。

```python
approved = (
    "One white dish on oak, viewed from above. "
    "Keep 2 dividers and 3 empty compartments."
)
template = (
    "One white dish on oak, viewed from above. "
    "Keep {dividers} dividers and {compartments} empty compartments."
)
item = {"dividers": 2, "compartments": 3}
draft = template.format(**item)
wrong = template.format(dividers=item["dividers"],
                        compartments=item["dividers"])


def check(text):
    if not isinstance(text, str) or sum(not c.isspace() for c in text) < 3:
        return "short"
    if "{dividers}" in text or "{compartments}" in text:
        return "unfilled"
    return "match" if text == approved else "review"


for text in ["D 3", "D 3 X", template, wrong, draft + " Remove a divider.", draft]:
    print(check(text))
```

| 输入 | 本地输出 | 下一步 |
| --- | --- | --- |
| `D 3` | `short` | 只有两个非空白字符，补上场景和结构要求。 |
| `D 3 X` | `review` | 刚好三个非空白字符，仍然只有货号。 |
| `template` | `unfilled` | 变量名还留在文字里，先填值。 |
| `wrong` | `review` | 把第二个取值改回格数，再生成提示词。 |
| 核准稿后又写「去掉一道隔棱」 | `review` | 查明哪一步追加了冲突指令。只查关键词会漏掉它。 |
| `draft` | `match` | 与核准稿逐字一致，继续检查[实拍地址与款号](2026-12-23-scene-source.md#简体中文)。 |

这段代码只检查提示词。它按 Python 的空白判断计数，只识别示例中的两个占位符。**逐字比较只适合固定文案。** 同义改写也会送审，输出标签都是本地约定。即使文字一致，仍要对照成图和实拍，沿碟子外沿绕一圈，确认只有一只碟子，再逐道检查隔棱两端是否都接上内壁。若画成三个分开的碟子，或隔棱中途断开，退回重做。

Mavowow 发布 · 2027-01-01 核对公开 v1 文档 · AI 辅助编写。已离线运行六组模拟输入。商品与核准稿均为示例，未调用线上接口、生成图片或检查实物。

## English

**Keep separate fields for dividers and compartments, then inspect the final prompt after filling the template.** A rectangular dipping dish with two parallel dividers has three compartments, one each on the left, in the middle and on the right. Reading the divider count twice produces “Keep 2 dividers and 2 empty compartments.” A length check alone will miss the error.

The [Mavowow v1 image reference](https://mavowow.com/en/openapi/reference?utm_source=github&utm_medium=referral&utm_campaign=developer_resources&utm_content=api_dish-prompt) requires a `prompt` with at least three non-whitespace characters for `POST /openapi/v1/images/generations`. For a scene change based on a product photo, choose a model that supports editing, set `mode=edit` and supply a public HTTPS image URL the model can access in `image_urls`. Describe the setting and the product features to keep.

### Carry both counts from the photo into the brief

Suppose you have permission to use a top-down photo of this white dish publicly. Both dividers reach all the way from one inner wall to the opposite wall. An editor checks the photo and approves this wording.

> One white dish on oak, viewed from above. Keep 2 dividers and 3 empty compartments.

Save the approved wording independently. If the same faulty template produces both the approved copy and the draft, the two strings can agree on the wrong number. Both language versions use the same English text for this comparison.

### Run a check before submission

Save the code as `dish.py` and run `python3 dish.py`. The variable `wrong` simulates reading the divider count twice. Compare the six lines of output with the rows below.

```python
approved = (
    "One white dish on oak, viewed from above. "
    "Keep 2 dividers and 3 empty compartments."
)
template = (
    "One white dish on oak, viewed from above. "
    "Keep {dividers} dividers and {compartments} empty compartments."
)
item = {"dividers": 2, "compartments": 3}
draft = template.format(**item)
wrong = template.format(dividers=item["dividers"],
                        compartments=item["dividers"])


def check(text):
    if not isinstance(text, str) or sum(not c.isspace() for c in text) < 3:
        return "short"
    if "{dividers}" in text or "{compartments}" in text:
        return "unfilled"
    return "match" if text == approved else "review"


for text in ["D 3", "D 3 X", template, wrong, draft + " Remove a divider.", draft]:
    print(check(text))
```

| Input | Local result | What to do |
| --- | --- | --- |
| `D 3` | `short` | Only two non-whitespace characters. Add the scene and structural details. |
| `D 3 X` | `review` | Exactly three non-whitespace characters, still just a product code. |
| `template` | `unfilled` | The variable names are still present. Fill in the values. |
| `wrong` | `review` | Read the compartment count for the second value and rebuild the prompt. |
| Approved text followed by “Remove a divider.” | `review` | Find the step that appended the conflicting instruction. A keyword check alone could miss it. |
| `draft` | `match` | Exact match. Next, [check the photo URL against the SKU](2026-12-23-scene-source.md#english). |

The code checks only the prompt. It uses Python’s whitespace rules and recognizes only the two placeholders shown here. **Use exact matching only for fixed copy.** Even a paraphrase goes to review. All labels are local decisions. Once you have an image, compare it with the photo. Trace the outer rim to confirm there is one dish, then follow both dividers to see whether each meets the inner wall at both ends. Send it back if you see three separate dishes or a gap in a divider.

Published by Mavowow · Public v1 reference checked 2027-01-01 · Written with AI assistance. We ran six simulated inputs offline. The dish and approved wording are illustrative. We did not call the live API, generate images or inspect a physical item.
