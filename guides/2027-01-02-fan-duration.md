# [mavowow.com](https://mavowow.com) · 拍折扇展开的 8 秒长镜头，AI 模型只有 4 秒和 12 秒两档，能用吗？ / Can a model offering 4 and 12 seconds film a fan opening in one 8-second shot?

## 简体中文

**如果要求直接生成一条 8 秒的原片，只提供 4 秒和 12 秒两档的模型就不合适。** 8 秒落在两档之间，不能据此认定可以选。两段 4 秒拼起来也不符合一镜到底的要求。

假设店铺要用一张已获授权的照片做首帧。照片里的折扇是合拢的，镜头要连续拍到扇面完全展开。先问剪辑师能否裁掉片尾。如果允许，可以另评估 12 秒原片，前提是前 8 秒完整保留开扇动作。下例按原片恰好 8 秒、不剪辑的要求选模型。

### 先查同一个模型的两项能力

根据 [Mavowow v1 接口参考](https://mavowow.com/zh/openapi/reference?utm_source=github&utm_medium=referral&utm_campaign=developer_resources&utm_content=api_fan-duration)，模型能力会变。先在服务端查 `GET /openapi/v1/models`，按模型 ID 核对支持的时长。再对照 `POST /openapi/v1/videos/generations` 的字段说明。

- 用实拍做首帧，需要模型支持 `video_mode=i2v_first`。另一个模型有 8 秒选项，对当前模型没有帮助。
- `duration` 可选，填写时必须选该模型支持的值。本例要求明确指定 8 秒。选中模型后再做[首帧图片和请求字段检查](2026-12-17-product-video-first-frame.md#简体中文)。

### 用四份模拟清单离线筛选

每行先记能否指定首帧，再记可选秒数。A 和 D 都已核实所列时长适用于首帧模式。B 只支持文生视频，8 秒适用于那个模式。C 的时长资料还没查全，用 `None` 占位。只有确认是完整的离散选项，才填入正整数列表。遇到范围说明，先查清步长和适用模式，再整理选项。

模型代号、选项和判断标签均属虚构。清单格式由本例自定，接入时按实际响应整理数据。把代码保存为 `fan.py`，运行 `python3 fan.py`。

```python
choices = {
    "A": (True, [4, 12]),
    "B": (False, [8]),
    "C": (True, None),
    "D": (True, [8, 12]),
}


def screen(first_frame, seconds, target=8):
    if type(target) is not int or target <= 0:
        return "fix"
    if first_frame is False:
        return "mode"
    if first_frame is not True or type(seconds) is not list or not seconds:
        return "check"
    if any(type(n) is not int or n <= 0 for n in seconds):
        return "check"
    return "candidate" if target in seconds else "duration"


for name, (first_frame, seconds) in choices.items():
    print(name, screen(first_frame, seconds))
```

| 实际输出 | 怎么决定 |
| --- | --- |
| `A duration` | 两档都不符合原片要求，跳过。 |
| `B mode` | 虽有 8 秒，无法从指定照片起镜，跳过。 |
| `C check` | 暂缓，重新核对该模型的时长。缺资料时保留待查状态。 |
| `D candidate` | 两项都符合，进入请求检查。 |

代码只筛选首帧模式和时长。目标秒数填成 0 等无效值时会输出 `fix`，先更正交付单。若没有候选项，先补齐待查资料，再与剪辑师确认是否放宽剪辑限制。

**交片时先查原片是否正好 8 秒，再逐帧跟着最外侧那根扇骨看。** 若扇骨在中途跳到另一边，或镜头结束时扇面还没完全展开，就退回重做。时长匹配无法证明动作连续。

Mavowow 发布 · 2027-01-02 核对公开 v1 文档 · AI 辅助编写。已离线运行四组模拟输入。未调用线上接口、查询真实模型清单或生成视频。

## English

**If the original clip must run exactly 8 seconds, skip a model that offers only 4 and 12 seconds.** You can’t infer support for intermediate values from the two endpoints. Joining two 4-second clips would break the single-take requirement.

Suppose a shop wants to start with an authorized photo of a closed folding fan and follow it until it opens fully. Ask the editor whether trimming the end is allowed. If so, a 12-second clip could work if the entire action fits within its first 8 seconds. Here the editor needs an uncut 8-second original.

### Check both requirements against the same model

The [Mavowow v1 API reference](https://mavowow.com/en/openapi/reference?utm_source=github&utm_medium=referral&utm_campaign=developer_resources&utm_content=api_fan-duration) notes that capabilities can change. On your server, call `GET /openapi/v1/models` to look up durations by model ID. Compare the result with the fields for `POST /openapi/v1/videos/generations`.

- Starting from the photo requires support for `video_mode=i2v_first`. An 8-second option on another model won’t help.
- `duration` is optional. If you supply it, choose a supported value for that model. This brief calls for an explicit 8 seconds. After shortlisting a model, [check the first frame and request fields](2026-12-17-product-video-first-frame.md#english).

### Screen four fictional models offline

Each row records support for a first frame, followed by the available durations in seconds. For A and D, the listed durations apply to first-frame mode. B only supports text-to-video, so its 8-second option applies to that mode. C has incomplete duration information, marked with `None`. Use a list of positive integers only for a complete set of discrete choices. If you see a range, verify the step size and applicable mode before listing the options.

The models, options and result labels are fictional. This example uses a local data structure. Map the actual API response to it before use. Save the code as `fan.py` and run `python3 fan.py`.

```python
choices = {
    "A": (True, [4, 12]),
    "B": (False, [8]),
    "C": (True, None),
    "D": (True, [8, 12]),
}


def screen(first_frame, seconds, target=8):
    if type(target) is not int or target <= 0:
        return "fix"
    if first_frame is False:
        return "mode"
    if first_frame is not True or type(seconds) is not list or not seconds:
        return "check"
    if any(type(n) is not int or n <= 0 for n in seconds):
        return "check"
    return "candidate" if target in seconds else "duration"


for name, (first_frame, seconds) in choices.items():
    print(name, screen(first_frame, seconds))
```

| Observed output | Decision |
| --- | --- |
| `A duration` | Skip. Neither option meets the original clip requirement. |
| `B mode` | Skip. It offers 8 seconds but cannot start from the specified photo. |
| `C check` | Keep this model pending until you verify its duration options. |
| `D candidate` | Both checks pass. Continue with the request review. |

The code only screens for first-frame support and duration. An invalid target such as 0 returns `fix`. Correct the brief first. If the shortlist is empty, resolve any pending checks, then ask the editor whether trimming is acceptable.

**Check that the original runs exactly 8 seconds, then follow the outermost rib of the fan frame by frame.** Send the clip back if the rib jumps across the frame or the fan never opens fully. Matching the duration alone cannot establish continuity.

Published by Mavowow · Public v1 reference checked 2027-01-02 · Written with AI assistance. We ran four simulated inputs offline. We did not call the live API, retrieve a live model list or generate video.
