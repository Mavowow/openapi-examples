# [mavowow.com](https://mavowow.com) · 白底图在电脑上能打开，为什么 API 换场景还会报错？ / Why can a product photo open locally yet fail in a scene edit?

## 简体中文

**先查模型能否通过公网 HTTPS 地址读到这张商品图。** 电脑上的文件路径只告诉你原片存在哪里。一个需要店员登录才能看图的分享页，也可能只让模型看到登录界面。

假设要把黄色书立 B7 从白底换到书架上。B7 立板中央有一个圆孔，另一款 B8 是三角孔。两款的正面照都叫 `front.jpg`。即使图片可以读取，只按文件名选图也可能给 B7 用上 B8 的照片。

### 把实拍和场景要求分开写

按 [Mavowow v1 图片接口文档](https://mavowow.com/zh/openapi/reference#images)，在服务端向 `POST /openapi/v1/images/generations` 提交任务时，选支持编辑的模型，设 `mode=edit`，把模型可访问的公网 HTTPS 图片地址放入 `image_urls`。缺图就先停下补图。自动切到 `generate` 会丢掉这款书立的实拍依据。

在 `prompt` 里说明要保留的结构和新场景。可以这样写。

> 一只黄色书立放在浅木书架上，底板贴紧层板，左侧自然光。保留立板中央的圆孔，从孔里能看见后面的浅灰墙面。不要加书或第二只书立。

### 离线排查六个候选地址

把脚本存成 `scene_source.py`，运行 `python3 scene_source.py`。假设素材负责人已批准清单中的两张图用于公开展示。清单、状态名和地址都是演示数据。脚本按完整地址查表，逐个检查准备放入 `image_urls` 的候选值。

```python
approved = {
    "https://example.invalid/B7/front.jpg": "B7",
    "https://example.invalid/B8/front.jpg": "B8",
}


def screen(sku, url):
    if not isinstance(url, str) or not url.strip():
        return "missing"
    if not url.lower().startswith("https://"):
        return "need-https"
    if url not in approved:
        return "unlisted"
    if approved[url] != sku:
        return "wrong-sku"
    return "check-access"


for candidate in [
    None,
    "photos/B7/front.jpg",
    "http://example.invalid/B7/front.jpg",
    "https://example.invalid/share/B7",
    "https://example.invalid/B8/front.jpg",
    "https://example.invalid/B7/front.jpg",
]:
    print(screen("B7", candidate))
```

| 输入顺序 | 实际输出 | 下一步 |
| --- | --- | --- |
| 1 · 缺图 | `missing` | 补齐 B7 实拍 |
| 2、3 · 本地路径、HTTP 地址 | 均为 `need-https` | 索取已获授权的 HTTPS 图片地址 |
| 4 · 分享页 | `unlisted` | 核对素材清单。脚本只知道该地址未登记 |
| 5 · B8 的同名照片 | `wrong-sku` | 按货号找回圆孔款 |
| 6 · B7 登记地址 | `check-access` | 继续核实图片能否读取 |

**最后一行仍需检查可访问性。** 示例中的 `example.invalid` 无法用于实际取图。脚本只查前缀和清单，不能证明模型能读取图片。使用真实素材时，请素材负责人核对获准公开的链接在未登录时能否直接显示正确原图。这个检查也不能保证模型取图成功。涉及内部资料或权限不清时，暂停并更换素材，保留原有访问限制。

### 收到错误或取回成图后怎么做？

若收到 `400 invalid_media_url`，先读 `error.code` 和 `message`，保留 `request_id` 和已有任务号。先修正素材地址，避免原样重发。同批还有其他错误时，按[各款回执分类](2026-12-20-sku-responses.md#简体中文)分别处理。

取回场景图后，参考[商品换背景的审图方法](https://mavowow.com/zh/ai-ecommerce/product-background?utm_source=github&utm_medium=referral&utm_campaign=developer_resources&utm_content=api_scene-source)。对照实拍检查圆孔和底板。若圆孔变成三角孔，先查实际选用的原片，再决定换图还是返工。若底板悬空，补写底板与层板的接触位置和光向，再查投影。

Mavowow 发布 · 资料核对 2026-12-23 · AI 辅助编写。已核对公开说明并离线运行示例。书立为假设商品，未请求图片、调用线上接口或生成场景图。

## English

**Check whether the model can fetch the product photo from a public HTTPS URL.** A local path tells you where the file lives on your computer. A sharing page that opens for a signed-in employee may show the model only a login screen.

Suppose you want to move yellow bookend B7 from a white background to a bookshelf. Its upright panel has a round hole in the center. The B8 version has a triangular hole. Both front views are named `front.jpg`. Matching by filename alone could send the B8 photo for a B7 edit even if the file is accessible.

### Supply the source photo separately from the scene instructions

The [Mavowow v1 image reference](https://mavowow.com/en/openapi/reference#images) describes how to submit a task from your server to `POST /openapi/v1/images/generations`. Choose a model that supports editing, set `mode=edit` and put a public HTTPS image URL the model can access in `image_urls`. Pause if the photo is missing. Falling back to `generate` would discard the photographic reference for this product.

Use `prompt` to describe the new setting and the features to preserve. Try this direction.

> Place one yellow bookend on a pale wooden shelf with the base flat against the shelf and natural light from the left. Keep the round hole in the center of the upright panel. Show the light gray wall through it. Add no books or second bookend.

### Screen six candidates offline

Save the script as `scene_source.py` and run `python3 scene_source.py`. Assume the asset manager has cleared both listed photos for public display. The inventory, labels and addresses are examples. The script looks up each candidate for `image_urls` by its full address.

```python
approved = {
    "https://example.invalid/B7/front.jpg": "B7",
    "https://example.invalid/B8/front.jpg": "B8",
}


def screen(sku, url):
    if not isinstance(url, str) or not url.strip():
        return "missing"
    if not url.lower().startswith("https://"):
        return "need-https"
    if url not in approved:
        return "unlisted"
    if approved[url] != sku:
        return "wrong-sku"
    return "check-access"


for candidate in [
    None,
    "photos/B7/front.jpg",
    "http://example.invalid/B7/front.jpg",
    "https://example.invalid/share/B7",
    "https://example.invalid/B8/front.jpg",
    "https://example.invalid/B7/front.jpg",
]:
    print(screen("B7", candidate))
```

| Input order | Observed output | Next step |
| --- | --- | --- |
| 1 · Missing photo | `missing` | Obtain the B7 photo |
| 2 and 3 · Local path and HTTP URL | Both return `need-https` | Request an approved HTTPS image URL |
| 4 · Sharing page | `unlisted` | Check the inventory. The script only knows that this URL is absent |
| 5 · B8 photo with the same filename | `wrong-sku` | Use the SKU to find the round-hole version |
| 6 · Listed B7 URL | `check-access` | Check whether the image is accessible |

**The last row still calls for an access check.** The example domain `example.invalid` cannot serve a real image. This script checks only the prefix and inventory. It cannot establish that the model can fetch the photo. For an actual job, ask the asset manager to check that the approved public link displays the correct photo directly when signed out. Even that check cannot guarantee a successful model fetch. If the material is private or permissions are unclear, pause and obtain a different asset. Keep existing access controls in place.

### Handle an error or review the returned scene

For `400 invalid_media_url`, read `error.code` and `message`. Keep the `request_id` and any task ID. Correct the media URL before trying again. If other variants have different errors, [sort the responses by SKU](2026-12-20-sku-responses.md#english).

Once the image arrives, follow the [background review guidance](https://mavowow.com/en/ai-ecommerce/product-background?utm_source=github&utm_medium=referral&utm_campaign=developer_resources&utm_content=api_scene-source). Compare the opening and the base with the original photo. If the round hole became a triangle, check which photo was actually supplied before deciding whether to replace the source or revise the edit. If the base floats, clarify where it touches the shelf and where the light comes from, then recheck the shadow.

Published by Mavowow · Sources checked 2026-12-23 · Written with AI assistance. We checked the public documentation and ran the example offline. The bookends are hypothetical. We did not fetch images, call the live API or generate a scene.
