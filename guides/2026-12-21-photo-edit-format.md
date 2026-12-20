# [mavowow.com](https://mavowow.com) · 鼠标实拍换背景能直接出 GIF 吗？ / Can a mouse photo edit produce a GIF with GPT Image 2.6?

## 简体中文

**要给在售鼠标的实拍换背景，保留原片，用 `edit` 并选 `png`。** 按 [Mavowow v1 图片接口文档](https://mavowow.com/zh/openapi/reference#images)，GPT Image 2.6 的 `output_format` 在编辑模式下只列出 `png`。只靠文字构思一张新图时，`generate` 支持 `png`（默认）、`svg` 和 `gif`。

假设运营交来一张左侧带两枚按键的鼠标实拍，要求换成木纹桌面并交付 GIF。这里有两个决定。

1. **商品依据。** `POST /openapi/v1/images/generations` 使用原片编辑时，以 `image_urls` 传入有权使用且模型可访问的公网 HTTPS 图片地址。提示词可以写「只换成浅木纹桌面，保留左侧两枚按键的位置、间距及滚轮颜色」。
2. **交付格式。** 若必须交 GIF，先请需求方确认能否用审核通过的 PNG 另做动画。不要为了让格式通过就删去原片改做文生图。只有另立的文字概念稿才走下面的 `concept` 分支。

### 离线检查工单与请求是否相符

保存为 `photo_format.py`，运行 `python3 photo_format.py`。`brief` 来自独立的工单，不能从待检查请求反推。本例只认工单指定的一张图，要求显式填写格式。`None` 代表省略 `image_urls`，示例网址仅用于字符串比对。工单名和返回值都是本地约定。

```python
photo = "https://example.com/mouse-left.jpg"


def check(brief, mode, image_urls, output_format):
    if brief == "listing":
        if mode != "edit" or image_urls != [photo]:
            return "restore-photo"
        return "ok" if output_format == "png" else "review-format"
    if brief == "concept" and mode == "generate" and image_urls is None:
        if output_format in ("png", "svg", "gif"):
            return "ok"
        return "review-format"
    return "review-brief"


cases = [
    ("listing", "edit", [photo], "png"),
    ("listing", "edit", [photo], "gif"),
    ("listing", "generate", None, "gif"),
    ("concept", "generate", None, "gif"),
]
for row in cases:
    print(check(*row))
```

四行应依次为 `ok`、`review-format`、`restore-photo`、`ok`。**对照最后两行，三个请求参数完全相同。** 第三行仍要交在售款的实拍编辑图，须恢复 `edit` 和原图地址，再处理格式冲突。第四行只做构思，可以用文生 GIF。把第一行的 `png` 改为 `svg`，也应得到 `review-format`。

此检查只覆盖上述模型的两种示例工单。它不会检查链接可达性，也不验证完整请求。接入前先[核对当前模型列表](https://mavowow.com/zh/openapi/reference?utm_source=github&utm_medium=referral&utm_campaign=developer_resources&utm_content=api_photo-edit-format#models)。取回结果后，[按任务号找到对应版本](2026-12-18-asset-handoff.md#简体中文)，对照实拍核对两枚侧键的位置、间距和滚轮颜色。若两枚侧键合成一枚，退回重做，不能仅凭 `ok` 交付。

Mavowow 发布 · 2026-12-21 核对公开 v1 文档 · AI 辅助编写。两版代码均已离线运行，未调用线上接口或生成图片。

## English

**To change the background of a mouse you sell, keep the source photo, use `edit` and select `png`.** The [Mavowow v1 image reference](https://mavowow.com/en/openapi/reference#images) lists only `png` for GPT Image 2.6 edits. For a new image based on text alone, `generate` supports `png` (the default), `svg` and `gif` as the `output_format`.

Suppose a merchandiser sends a photo of a mouse with two buttons on the left. The brief asks for a wood desk background and a GIF. Make two decisions before submitting.

1. **Product reference.** For an edit with `POST /openapi/v1/images/generations`, supply an authorized photo in `image_urls` at a public HTTPS URL the model can access. Try “Change only the surface to a light wood desk. Preserve the positions and spacing of both left-side buttons and the scroll wheel color.”
2. **Delivery format.** If a GIF is essential, ask whether the team can animate a reviewed PNG separately. Dropping the photo to allow a GIF would remove the reference for this SKU. Reserve the `concept` branch below for a separate text-only brief.

### Check the request against the brief offline

Save this as `photo_format.py` and run `python3 photo_format.py`. Read `brief` from the original work order independently of the request. This example requires one specific photo for the listing and an explicit format for both jobs. `None` means the request omits `image_urls`. The sample URL is just a string for comparison. The brief names and results are local labels.

```python
photo = "https://example.com/mouse-left.jpg"


def check(brief, mode, image_urls, output_format):
    if brief == "listing":
        if mode != "edit" or image_urls != [photo]:
            return "restore-photo"
        return "ok" if output_format == "png" else "review-format"
    if brief == "concept" and mode == "generate" and image_urls is None:
        if output_format in ("png", "svg", "gif"):
            return "ok"
        return "review-format"
    return "review-brief"


cases = [
    ("listing", "edit", [photo], "png"),
    ("listing", "edit", [photo], "gif"),
    ("listing", "generate", None, "gif"),
    ("concept", "generate", None, "gif"),
]
for row in cases:
    print(check(*row))
```

Expect `ok`, `review-format`, `restore-photo` and `ok` in order. **Compare the last two rows. All three request inputs match.** The third row still requires the actual product photo. Restore `edit` and the source URL, then resolve the format conflict. The fourth row is a concept sketch, so a text-to-image GIF passes. Change `png` to `svg` in the first row and expect `review-format` there too.

This check covers only these two sample briefs for this model. It checks neither URL reachability nor the full request. [Check the current model catalog](https://mavowow.com/en/openapi/reference?utm_source=github&utm_medium=referral&utm_campaign=developer_resources&utm_content=api_photo-edit-format#models) before integration. When the result arrives, [match the version by task ID](2026-12-18-asset-handoff.md#english). Compare the positions and spacing of both side buttons and the scroll wheel color with the photo. If two buttons merge into one, return the image for revision even if the script printed `ok`.

Published by Mavowow · Public v1 documentation checked on 2026-12-21 · Written with AI assistance. Both examples ran offline. We made no live API calls and generated no images.
