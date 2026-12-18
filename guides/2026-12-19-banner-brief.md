# [mavowow.com](https://mavowow.com) · AI 商品横幅怎么给标题留白？用长嘴浇水壶检查构图 / How to leave headline space in an AI banner for a watering can

## 简体中文

**把商品最突出的部分也算进构图，再给标题划出边界。** 假设要用一张绿色长嘴浇水壶的实拍做横幅。只写“壶身放左边”，伸向右侧的壶嘴仍可能挡住标题。

### 把设计要求写进提示词

参考[商品换背景的构图说明](https://mavowow.com/zh/ai-ecommerce/product-background)，写清承托面、光向和留白范围。下面的比例由这份示例设计稿约定。

> 绿色浇水壶放在浅色园艺工作台上，整壶连同提手和朝右的壶嘴都在画面左侧 60% 内。柔光从右上方照入。右侧 40% 不放道具、不留投影。不要添加文字。

按 [Mavowow v1 接口文档](https://mavowow.com/zh/openapi/reference)，先查 `GET /openapi/v1/models`，确认图片模型支持编辑和所需的 16:9 比例。向 `POST /openapi/v1/images/generations` 提交实拍时用 `mode=edit`，在 `image_urls` 里提供模型可访问的公网 HTTPS 图片地址。先确认你有权使用和公开这张照片。用 `prompt` 描述画面，用 `aspect_ratio` 指定比例。

**如果实拍地址漏传，先停下来补图。** 这张横幅要展示指定商品，改用 `generate` 做文生图就丢了实拍依据。

### 离线检查请求和留白边界

将代码保存为 `banner.py`，运行 `python3 banner.py`。脚本只比较四个字段，使用虚构地址和事先约定的英文提示词。示例省略了模型等提交所需信息。

在 1200 × 675 像素的本地排版稿上，从左边第 0 列开始数，标题区占最右边的 480 列（第 720–1199 列）。`x` 是人工量出的商品最右侧像素列，下面用两个模拟值试边界。

```python
photo = "https://example.invalid/green-can.jpg"
brief = (
    "Keep the entire green watering can, handle and right-facing spout "
    "in the left 60% on a pale potting bench. Soft light from upper right. "
    "Keep the right 40% free of props and shadows. Add no text."
)


def matches(job):
    return (job.get("mode") == "edit"
            and job.get("image_urls") == [photo]
            and job.get("aspect_ratio") == "16:9"
            and job.get("prompt") == brief)


def clears_title(x):
    return type(x) is int and 0 <= x < 720


draft = dict(mode="edit", image_urls=[photo], aspect_ratio="16:9", prompt=brief)
print(matches(draft), matches(dict(draft, image_urls=[])))
print(clears_title(719), clears_title(720))
```

两行都应输出 `True False`。第一行依次检查原草稿和缺图草稿。第二行表明第 719 列仍在商品区，第 720 列已进入标题区。

| 环节 | 退回条件与处理 |
|---|---|
| 提交前 | 地址、模式、比例或提示词与定稿不符时，先核对版本。即使地址一致，也要另查图片能否打开、款式是否正确。 |
| 对照实拍 | 如果壶嘴缩短或翻转，哪怕标题区空出来了也退回。把整壶往左移，保留提手和壶嘴原有形状。 |
| 试排标题 | 叠上实际标题，检查字边和安全边距。若壶底悬空或投影压字，重新说明壶底贴住台面、投影向左。 |

**脚本不读图，也无法保证实际留白。** 多版候选图交接时，可接着看[如何按任务号选出当前版本](2026-12-18-asset-handoff.md#简体中文)。

Mavowow 发布 · 2026-12-19 核对公开资料 · AI 辅助编写。已离线运行示例，未调用线上接口、访问图片地址或生成横幅。

## English

**Fit the entire product within its part of the frame, including anything that sticks out.** Suppose you’re making a banner from a photo of a green watering can. Asking for the body on the left can still leave the long spout pointing straight into the headline.

### Turn the brief into a prompt

The [product background guide](https://mavowow.com/en/ai-ecommerce/product-background) explains how to specify the supporting surface, light direction and space for copy. The split below comes from this sample layout.

> Keep the entire green watering can, handle and right-facing spout in the left 60% on a pale potting bench. Soft light from upper right. Keep the right 40% free of props and shadows. Add no text.

Follow the [Mavowow v1 API reference](https://mavowow.com/en/openapi/reference). Check `GET /openapi/v1/models` for an image model that supports editing and the required 16:9 ratio. For a photo edit at `POST /openapi/v1/images/generations`, set `mode=edit`. Supply a public HTTPS image URL the model can access in `image_urls`. First confirm that you have permission to use the photo and make it public. Describe the scene in `prompt` and set the ratio in `aspect_ratio`.

**If the photo URL is missing, stop and restore it.** Switching to `generate` would turn this into a text-only job and lose the reference for the specific item on sale.

### Check the request and headline boundary offline

Save this as `banner.py` and run `python3 banner.py`. The script compares just four fields with the agreed brief using a placeholder URL. It omits the model and other details needed for submission.

In a local 1200 × 675 pixel layout, columns start at 0 on the left. The last 480 columns (720–1199) are reserved for the headline. Measure the rightmost product pixel by hand and use its column as `x`. Two mock values test the boundary below.

```python
photo = "https://example.invalid/green-can.jpg"
brief = (
    "Keep the entire green watering can, handle and right-facing spout "
    "in the left 60% on a pale potting bench. Soft light from upper right. "
    "Keep the right 40% free of props and shadows. Add no text."
)


def matches(job):
    return (job.get("mode") == "edit"
            and job.get("image_urls") == [photo]
            and job.get("aspect_ratio") == "16:9"
            and job.get("prompt") == brief)


def clears_title(x):
    return type(x) is int and 0 <= x < 720


draft = dict(mode="edit", image_urls=[photo], aspect_ratio="16:9", prompt=brief)
print(matches(draft), matches(dict(draft, image_urls=[])))
print(clears_title(719), clears_title(720))
```

Both lines should print `True False`. The first compares the original draft with one missing the photo. The second shows that column 719 is still inside the product area and column 720 enters the headline area.

| Stage | When to send it back and what to change |
|---|---|
| Before submission | Check the version if the URL, mode, ratio or prompt differs from the approved brief. Even if the URL matches, check that the photo opens and shows the right product. |
| Against the photo | Reject a shortened or flipped spout even if the headline now fits. Shift the whole can left and preserve the original handle and spout shapes. |
| With the headline | Overlay the actual headline and check the letter edges and safe margins. If the can floats or a shadow crosses the text, specify a base resting on the bench and a shadow falling left. |

**The script cannot inspect pixels or guarantee clear space.** If several revisions are in flight, see [how to select the current version by task ID](2026-12-18-asset-handoff.md#english).

Published by Mavowow · Public sources checked on 2026-12-19 · Written with AI assistance. We ran the example offline. We made no live API calls, fetched no photos and generated no banner.
