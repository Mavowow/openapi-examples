# [mavowow.com](https://mavowow.com) · 商品主图做视频首帧，提交前查什么？ / How to check a first-frame product video request

## 简体中文

**用商品主图开场，先查模型能否接收首帧，再检查图片、提示词和输出设置。** 例如给台灯拍一段推近转轴的镜头，可用服务端程序读取模型列表，用本地脚本检查请求草稿，最后用播放器对照实拍检查镜头。

### 先确认接口要求

按 [Mavowow v1 文档](https://mavowow.com/zh/openapi/reference)，从服务端调用 `GET /openapi/v1/models`，按模型 ID 核对当前选项。确认支持 `i2v_first`，再为 `POST /openapi/v1/videos/generations` 准备以下内容。

- 填写 `model`，将 `video_mode` 设为 `i2v_first`。把有权使用的主图地址放进 `image_urls`。缺图时先补图，别让程序自动切换到文生视频。
- `prompt` 至少含 3 个非空白字符。写清镜头往哪里移动，例如「缓慢推向台灯转轴」。
- `duration` 和 `resolution` 可选。填入时核对模型支持的值。若还要指定画幅，按模型确认字段用 `ratio` 还是 `aspect_ratio`。

### 离线检查一张主图和两组交付规格

假设剪辑师只接收两种组合，5 秒配 1080p，或 10 秒配 720p。**逐项合法的参数也可能拼出交付单以外的组合。** 下例的 `presets` 是自定的交付清单，模型名、地址和规格均为演示值。清单结构与数值均不代表接口返回。保存为 `frame.py`，运行 `python3 frame.py`。

```python
def check(job, presets):
    mode = job.get("video_mode")
    if mode != "i2v_first":
        return "mode"
    photos = job.get("image_urls")
    if not (isinstance(photos, list) and len(photos) == 1
            and isinstance(photos[0], str) and photos[0].strip()):
        return "photo"
    text = job.get("prompt")
    if not isinstance(text, str) or len("".join(text.split())) < 3:
        return "prompt"
    key = (job.get("model"), mode)
    if key not in presets:
        return "model"
    pair = (job.get("duration"), job.get("resolution"))
    return "pass" if pair in presets[key] else "pair"


presets = {("demo", "i2v_first"): {(5, "1080p"), (10, "720p")}}
job = dict(model="demo", video_mode="i2v_first",
           image_urls=["https://example.invalid/lamp.jpg"],
           prompt="Slow push toward the lamp hinge.",
           duration=5, resolution="1080p")
for change in [{}, {"video_mode": "t2v"}, {"image_urls": []},
               {"prompt": "a b"}, {"model": "other"},
               {"duration": 10}, {"duration": 10, "resolution": "720p"}]:
    print(check({**job, **change}, presets))
```

应依次输出 `pass`、`mode`、`photo`、`prompt`、`model`、`pair`、`pass`，每行一项。每次都从原稿开始。**对照最后两行检查时长与分辨率。** 只改为 10 秒会保留 1080p，超出这份交付清单。若剪辑师要求 10 秒，且模型支持目标设置，再将分辨率一并改为 720p。

一张主图、时长和分辨率都必填，属于本例的本地规则。`pass` 只说明草稿通过这些检查。脚本不会访问图片地址，也不验证线上模型。接下来可查看[仓库中的离线流程](../README.zh-CN.md)。成片交付前建议暂停在首帧和推近后的画面，对照实拍检查转轴连接处，发现结构变化就退回该镜头。

Mavowow 发布 · 2026-12-17 · AI 辅助编写。已核对公开文档并运行离线示例。未请求线上接口，未生成或评估视频。

## English

**To open with a specific product photo, confirm that the model supports a first frame. Then check the photo, prompt and output settings.** For a shot that moves toward a desk lamp’s hinge, use a server-side client to read the model catalog, a local script to check the draft request and a video player to compare the shot with the source photo.

### Check the API requirements

Follow the [Mavowow v1 reference](https://mavowow.com/en/openapi/reference). Call `GET /openapi/v1/models` from your server and check the current options for your model ID. Confirm support for `i2v_first` before preparing a request to `POST /openapi/v1/videos/generations`.

- Supply `model` and set `video_mode` to `i2v_first`. Put the URL of a product photo you have permission to use in `image_urls`. If the photo is missing, ask for it. Avoid silently switching to text-to-video.
- Use at least three non-whitespace characters in `prompt`. Specify where the camera should move, as in “Slow push toward the lamp hinge.”
- Both `duration` and `resolution` are optional. If supplied, choose supported values. For an aspect ratio, check whether the model uses `ratio` or `aspect_ratio`.

### Test one photo and two delivery presets offline

Suppose the editor accepts only five seconds at 1080p or ten seconds at 720p. **Two individually valid settings can still form a pair the editor cannot use.** Here `presets` is a custom delivery checklist. Its structure, the model name, URL and settings are illustrative. They do not describe an API response. Save as `frame.py` and run `python3 frame.py`.

```python
def check(job, presets):
    mode = job.get("video_mode")
    if mode != "i2v_first":
        return "mode"
    photos = job.get("image_urls")
    if not (isinstance(photos, list) and len(photos) == 1
            and isinstance(photos[0], str) and photos[0].strip()):
        return "photo"
    text = job.get("prompt")
    if not isinstance(text, str) or len("".join(text.split())) < 3:
        return "prompt"
    key = (job.get("model"), mode)
    if key not in presets:
        return "model"
    pair = (job.get("duration"), job.get("resolution"))
    return "pass" if pair in presets[key] else "pair"


presets = {("demo", "i2v_first"): {(5, "1080p"), (10, "720p")}}
job = dict(model="demo", video_mode="i2v_first",
           image_urls=["https://example.invalid/lamp.jpg"],
           prompt="Slow push toward the lamp hinge.",
           duration=5, resolution="1080p")
for change in [{}, {"video_mode": "t2v"}, {"image_urls": []},
               {"prompt": "a b"}, {"model": "other"},
               {"duration": 10}, {"duration": 10, "resolution": "720p"}]:
    print(check({**job, **change}, presets))
```

Expect `pass`, `mode`, `photo`, `prompt`, `model`, `pair`, `pass`, one per line. Each case starts from the original draft. **Compare the last two lines to check duration and resolution together.** Changing only the duration to ten seconds keeps 1080p, which falls outside this brief. If the editor needs ten seconds and the model supports the requested settings, change the resolution to 720p as well.

This example requires one photo and a delivery preset as local rules. A `pass` only covers these checks. The script never fetches the image or verifies a live model. Next, try the [offline walkthrough](../README.md). Before delivery, pause at the opening frame and again after the camera moves in. Compare the hinge joint with the source photo and reject the shot if its structure changes.

Published by Mavowow · 2026-12-17 · Written with AI assistance. We checked the public reference and ran the offline example. We did not call the live API, generate a video or evaluate footage.
