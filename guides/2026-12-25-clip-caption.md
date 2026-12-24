# [mavowow.com](https://mavowow.com) · 商品短片换背景，哪一版源视频能对上字幕？ / Which product video cut keeps the feature visible during its caption?

## 简体中文

**先用剪辑软件标出卖点连续可见的时段，再用脚本核对待编辑的源视频。** 假设要给拉链包的开合短片换桌面背景。字幕「内置红色挂环」出现的整个时段，买家都得看清挂环。两版短片开头和结尾相同，旧版中途有手遮挡。只看首尾截图就会漏掉这次遮挡。

### 先分清源视频和参考图

按 [Mavowow v1 接口参考](https://mavowow.com/zh/openapi/reference)，在服务端用 `GET /openapi/v1/models` 查看当前模型。只有部分模型支持视频编辑。准备 `POST /openapi/v1/videos/generations` 时，先确认所选模型支持 `v2v_edit`，再把 `video_mode` 设为该值。无法确认就暂停。

`source_video_url` 用于视频编辑或扩展的源视频，`image_urls` 可传首帧、尾帧或参考图。通用字段表将两者列为可选。本例要沿用原片的开合动作，团队要求提供有权使用的源视频。只有静帧就先找回原片。如果另开一项从照片起镜的任务，可参照[首帧检查示例](2026-12-17-product-video-first-frame.md#简体中文)。

### 离线找出字幕期间的第一处缺口

假设剪辑师从每版片头起按毫秒标记挂环完整可见的区间。区间含起点、不含终点。字幕占用 `[1200, 1800)`，共 600 毫秒。把下例保存为 `clip.py`，运行 `python3 clip.py`。地址、标记和输出标签都是模拟数据。脚本只看两个请求字段和本地标记，省略了实际请求必填的 `model` 和 `prompt`。

```python
old = "https://example.invalid/old.mp4"
new = "https://example.invalid/new.mp4"
visible = {old: [(900, 1500), (1550, 2100)], new: [(1200, 1800)]}


def check(job, start=1200, end=1800):
    if job.get("video_mode") != "v2v_edit":
        return "mode"
    url = job.get("source_video_url")
    if not url:
        return "source"
    if url not in visible:
        return "unmarked"
    if not 0 <= start < end:
        raise ValueError("invalid caption interval")
    cursor = start
    for left, right in sorted(visible[url]):
        if left > cursor:
            break
        cursor = max(cursor, right)
        if cursor >= end:
            return "covered"
    return f"gap@{cursor}"


for mode, source in [("i2v_first", new), ("v2v_edit", None),
                     ("v2v_edit", "https://example.invalid/other.mp4"),
                     ("v2v_edit", old), ("v2v_edit", new)]:
    print(check(dict(video_mode=mode, source_video_url=source)))
```

依次输出 `mode`、`source`、`unmarked`、`gap@1500` 和 `covered`。前三项分别需要核对模式、补源视频、给所选版本补标记。

**把播放头移到旧版的 1500 毫秒处。** 两段可见时间之间有 50 毫秒的空档。新版恰好覆盖字幕时段。若手里只有旧版，可请剪辑师调整字幕时间，按新起止点重查，或补拍一段无遮挡的镜头。

脚本不读取视频，也不验证模型。换了剪辑版本就要重新标记。提交前再核对[模型列表与能力](https://mavowow.com/zh/openapi/reference?utm_source=github&utm_medium=referral&utm_campaign=developer_resources&utm_content=api_clip-caption#models)。拿到结果后，在剪辑时间线上叠加字幕，逐帧检查挂环是否仍连在原处、是否被手或字幕遮住。任一帧看不清就退回重审。

Mavowow 发布 · 资料核对 2026-12-25 · AI 辅助编写。已核对公开文档并运行离线示例。未调用线上 API，未生成或评测视频。

## English

**Mark when the feature stays visible in your video editor, then check the source cut with a script.** Suppose you need to change the tabletop in a shot of a zippered pouch opening and closing. Shoppers should see the red loop inside for as long as the caption “Red loop inside” appears. Two cuts share the same opening and closing frames. A hand briefly obscures the loop in the older cut. Checking only the endpoints misses the problem.

### Identify the source clip and reference images

Following the [Mavowow v1 reference](https://mavowow.com/en/openapi/reference), check the current models from your server with `GET /openapi/v1/models`. Only some models support video editing. When preparing `POST /openapi/v1/videos/generations`, confirm that your model supports `v2v_edit` before assigning that value to `video_mode`. Pause if you cannot confirm support.

`source_video_url` holds the source clip for editing or extension. `image_urls` can supply the first frame, last frame or reference images. The general field list marks both as optional. For this brief, the team requires a clip it has permission to use because the original opening and closing action matters. If you only have a still, recover the footage. For a separate shot starting from a photo, see the [first-frame checks](2026-12-17-product-video-first-frame.md#english).

### Find the first gap during the caption offline

Suppose the editor marks every interval when the entire loop is visible, in milliseconds from the start of each cut. Include the start and exclude the end. The caption occupies `[1200, 1800)`, a span of 600 milliseconds. Save this as `clip.py` and run `python3 clip.py`. The URLs, annotations and output labels are illustrative. The script checks two request fields against local annotations. It omits `model` and `prompt`, both required for a real request.

```python
old = "https://example.invalid/old.mp4"
new = "https://example.invalid/new.mp4"
visible = {old: [(900, 1500), (1550, 2100)], new: [(1200, 1800)]}


def check(job, start=1200, end=1800):
    if job.get("video_mode") != "v2v_edit":
        return "mode"
    url = job.get("source_video_url")
    if not url:
        return "source"
    if url not in visible:
        return "unmarked"
    if not 0 <= start < end:
        raise ValueError("invalid caption interval")
    cursor = start
    for left, right in sorted(visible[url]):
        if left > cursor:
            break
        cursor = max(cursor, right)
        if cursor >= end:
            return "covered"
    return f"gap@{cursor}"


for mode, source in [("i2v_first", new), ("v2v_edit", None),
                     ("v2v_edit", "https://example.invalid/other.mp4"),
                     ("v2v_edit", old), ("v2v_edit", new)]:
    print(check(dict(video_mode=mode, source_video_url=source)))
```

Expect `mode`, `source`, `unmarked`, `gap@1500` and `covered`, in order. For the first three, check the mode, recover the source clip or annotate the selected cut, respectively.

**Move the playhead to 1500 milliseconds in the older cut.** A 50-millisecond gap separates the two visible intervals. The newer cut covers the caption exactly. If only the old cut is available, ask the editor to retime the caption and rerun the check with its new boundaries, or reshoot with the loop in full view.

The script never reads a video or verifies a model. Mark each new cut separately. Before submitting, recheck the [model catalog and capabilities](https://mavowow.com/en/openapi/reference?utm_source=github&utm_medium=referral&utm_campaign=developer_resources&utm_content=api_clip-caption#models). Once the result arrives, overlay the caption in the editor. Check each frame for a shifted attachment point or a loop hidden by the hand or caption. Send the shot back for review if any frame fails.

Published by Mavowow · Sources checked 2026-12-25 · Written with AI assistance. We checked the public reference and ran the offline example. We did not call the live API, generate footage or evaluate a video.
