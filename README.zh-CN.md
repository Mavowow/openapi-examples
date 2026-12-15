# [mavowow.com](https://mavowow.com) · Mavowow OpenAPI 商品图与视频示例

[English](README.md) · [接口文档](https://mavowow.com/zh/openapi/reference) · [了解 API 接入](https://mavowow.com/zh/openapi?utm_source=github&utm_medium=referral&utm_campaign=developer_resources&utm_content=api_docs)

同一张黑色耳机实拍图可以用于两个独立任务。商品图让耳罩边缘从深色桌面上显出来，视频用原图作首帧，只让头梁上的反光移动。这里演示怎样构造请求、区分两次提交并查回各自的状态。

## 先离线运行

在本目录使用 Python 3.9 或更高版本，无需安装第三方包。

```sh
python3 demo.py
python3 -B -m unittest -v
```

第一条命令展示模拟的模型列表、两份请求体和任务状态变化。第二条运行离线测试。两者均无需密钥，不联网、不扣积分。演示中的模型名、网址、任务和返回内容均为虚构示例。

| 目的 | 接口，统一前缀为 `/openapi/v1` | 关键字段 |
|---|---|---|
| 选模型 | `GET /models` | 查看所需模式和模型支持的参数。 |
| 做一张商品图 | `POST /images/generations` | 传入照片时用 `mode=edit`，纯文字时用 `generate`。图片接口固定 `count=1`。 |
| 用商品图做首帧 | `POST /videos/generations` | 传入照片时用 `video_mode=i2v_first`，纯文字时用 `t2v`。 |
| 查单个任务 | `GET /tasks/{task_id}` | 用提交时返回的 `data.id` 查询，成功后从 `output` 取素材地址。 |

## 真实调用前先预览

**提交生成可能消耗积分。** 仅通过服务端环境变量 `MAVOWOW_API_KEY` 提供 API 密钥。不要把密钥放入命令行参数、浏览器前端或代码仓库。请在可信终端操作，查询结果可能包含私有素材链接。

1. 运行 `python3 demo.py --live models`，从返回结果选取支持所需模式的模型 ID，分别设置为 `IMAGE_MODEL` 和 `VIDEO_MODEL`。先核对模型默认参数与费用。
2. 将 `PHOTO` 设为已获授权、允许公开访问的 HTTPS 图片地址。避免在命令行传入保密素材或签名链接。以下两条只在本地预览。

```sh
python3 demo.py image --model "$IMAGE_MODEL" --photo "$PHOTO"
python3 demo.py video --model "$VIDEO_MODEL" --photo "$PHOTO"
```

3. 下列两条命令**按需选一条**。为对应的 `IMAGE_JOB` 或 `VIDEO_JOB` 设置并保存一个独立的幂等键，例如 UUID。幂等键长 8–128 位，可用英文字母、数字及 `._:-`。如要改提示词，预览和提交时都加上相同的 `--prompt "你的描述"`。

```sh
# 提交一次图片生成
python3 demo.py --live image --model "$IMAGE_MODEL" --photo "$PHOTO" \
  --idempotency-key "$IMAGE_JOB" --confirm-spend

# 可选，另行提交一次视频生成
python3 demo.py --live video --model "$VIDEO_MODEL" --photo "$PHOTO" \
  --idempotency-key "$VIDEO_JOB" --confirm-spend
```

4. 收到 HTTP 201 和 `queued` 表示任务已排队。把返回的 `data.id` 和 SKU、用途一起保存，将其设为 `TASK_ID`，用 `python3 demo.py --live task "$TASK_ID"` 查询一次。处于 `queued` 或 `processing` 时稍后再查。遇到 `succeeded`、`failed` 或 `canceled` 后停止查询。脚本只打印响应，不下载文件。

超时或遇到 5xx，先等待，再用完全相同的请求体和原幂等键重试。重放可能返回 HTTP 200 和原任务，可核对 `Idempotent-Replayed`。遇到 429，按 `Retry-After` 等待，或等已有任务结束。脚本不会自动重试。

发布前用实拍图核对耳罩、转轴和头梁形状。视频至少抽查首帧、中间帧与尾帧，确认反光移动时商品结构保持一致。

**核验范围** · 2026-12-15 对照了 [中文](https://mavowow.com/zh/openapi/reference)与[英文](https://mavowow.com/en/openapi/reference) v1 文档。测试仅验证本地逻辑和模拟 HTTP 交互。未实测线上模型可用性、生成质量或扣费。
