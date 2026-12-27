# [mavowow.com](https://mavowow.com) · 商品竖图不能裁边，怎么按宽高比选 AI 生图模型？ / How to choose an AI image model for a product photo you can’t crop

## 简体中文

**把交付宽高按原顺序约分，只保留明确支持这个比例的模型。** 假设要给长柄鞋拔做一张 1000 × 1500 像素的竖图，必须铺满画布，不能裁切、补边或拉伸。目标是 2:3。3:2 把方向颠倒了，4:5 虽然也是竖图，却会让靠近右边缘的挂绳面临被裁掉的风险。

把 4:5 图等比缩放到高 1500 像素，宽就有 1200 像素。居中裁成目标尺寸，左右各要去掉 100 像素。如果允许重新构图，这个方案可以另交设计师评估。

### 按模型逐个核对

根据 [Mavowow v1 接口参考](https://mavowow.com/zh/openapi/reference?utm_source=github&utm_medium=referral&utm_campaign=developer_resources&utm_content=api_portrait-ratio)，在服务端查询 `GET /openapi/v1/models`，按模型 ID 分别读取支持的比例和尺寸。不要把几个模型的选项合在一起。

- 只用文字构思画面时用 `mode=generate`。本例要按获授权的鞋拔实拍换背景，应选支持编辑的模型，用 `mode=edit`，在 `image_urls` 提供模型能访问的公网 HTTPS 地址。先确认允许公开该照片。
- 图片请求中可用 `aspect_ratio` 指定比例。另查所选模型接受的 `size` 或 `resolution` 取值。比例匹配不能保证输出像素尺寸。

### 离线筛选六组输入

把下面的代码保存为 `portrait.py`，运行 `python3 portrait.py`。假设画布使用方形像素。`a`、`b`、`c` 是三份虚构的本地清单，每项都已按宽、高约成最简整数对。接入时先把核实过的比例整理成这种格式。不要把这些集合当作接口返回结构或请求值。

```python
from math import gcd


def screen(w, h, ratios):
    if any(type(x) is not int or x <= 0 for x in (w, h)):
        return "fix"
    if not ratios:
        return "check"
    d = gcd(w, h)
    target = (w // d, h // d)
    return "candidate" if target in ratios else "skip"


a, b, c = {(2, 3)}, {(3, 2)}, {(4, 5)}
print([screen(1000, 1500, r) for r in (a, b, c, None)])
print([screen(w, 1500, a) for w in (999, 0)])
```

| 实际输出 | 如何处理 |
| --- | --- |
| 第一行 `['candidate', 'skip', 'skip', 'check']` | A 进入尺寸核对，B 方向相反，C 比例不符。最后一项缺资料，重新查该模型，暂缓提交。 |
| 第二行 `['skip', 'fix']` | 999 × 1500 约成 333:500，即使只差一列像素也不能自动改成 2:3。宽为 0 时先纠正交付单。 |

拿到文件后，核对实际宽高是否为 1000 × 1500 像素，再对照实拍看挂绳与柄端是否完整。尺寸不符时先查[转存副本](2026-12-26-saved-png.md#简体中文)。挂绳缺失时退回重排，给右侧多留空间。

Mavowow 发布 · 2026-12-28 核对公开接口文档 · AI 辅助编写。已离线运行六组输入，未调用线上接口、查询真实模型清单或生成商品图。

## English

**Reduce the delivery dimensions to width over height, keeping them in order. Shortlist only models with a confirmed match.** Suppose a long-handled shoehorn must fill a 1000 × 1500 pixel frame without cropping, padding or stretching. You need 2:3. A 3:2 image is landscape. A 4:5 image is portrait, but the hanging loop near the right edge could get cut off.

Scale a 4:5 image to 1500 pixels high and it measures 1200 pixels across. A centered crop would remove 100 pixels from each side. If the brief allows a new composition, a designer can assess that option separately.

### Check one model at a time

Follow the [Mavowow v1 reference](https://mavowow.com/en/openapi/reference?utm_source=github&utm_medium=referral&utm_campaign=developer_resources&utm_content=api_portrait-ratio) to query `GET /openapi/v1/models` from your server. Look up ratios and sizes by model ID. Keep each model’s options separate.

- Use `mode=generate` for a concept based on text alone. Here the job is to replace the background in an authorized photo of the shoehorn. Choose a model that supports editing, set `mode=edit` and put the photo’s public HTTPS URL in `image_urls`. The model must be able to reach it. Confirm permission to make the photo public first.
- The optional image field `aspect_ratio` sets the ratio. Check which values the model accepts for `size` or `resolution` separately. A matching ratio does not guarantee the requested pixel dimensions.

### Run six offline cases

Save this as `portrait.py` and run `python3 portrait.py`. Assume square pixels. The sets `a`, `b` and `c` stand in for three fictional models. For this local check, convert each verified ratio to a pair of integers in lowest terms, width first. Keep these sets local. Consult the API reference for request values and read the actual catalog response when integrating.

```python
from math import gcd


def screen(w, h, ratios):
    if any(type(x) is not int or x <= 0 for x in (w, h)):
        return "fix"
    if not ratios:
        return "check"
    d = gcd(w, h)
    target = (w // d, h // d)
    return "candidate" if target in ratios else "skip"


a, b, c = {(2, 3)}, {(3, 2)}, {(4, 5)}
print([screen(1000, 1500, r) for r in (a, b, c, None)])
print([screen(w, 1500, a) for w in (999, 0)])
```

| Observed output | Decision |
| --- | --- |
| Line 1 `['candidate', 'skip', 'skip', 'check']` | Check A’s size options next. B has the wrong orientation and C the wrong proportions. The last case lacks evidence. Look up that model again before submitting. |
| Line 2 `['skip', 'fix']` | The canvas at 999 × 1500 reduces to 333:500. Even a one-column difference rules out rounding to 2:3 here. A zero width means the brief needs correction. |

Check the delivered file for exactly 1000 × 1500 pixels. Compare the loop and handle tip with the original photo. For a size mismatch, inspect the [saved copy](2026-12-26-saved-png.md#english) first. If the loop is missing, ask for a new composition with more room on the right.

Published by Mavowow · Public API reference checked 2026-12-28 · Written with AI assistance. We ran six offline cases without calling the API, retrieving a live model catalog or generating product images.
