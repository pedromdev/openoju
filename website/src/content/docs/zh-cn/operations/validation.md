---
title: 验证
description: 端到端证明 API、存储、分析和边缘层均正常工作。
---

## 健康检查

```bash
curl -fsS https://openoju.example.com/api/health
```

响应包含 `status`（`ok` 或 `degraded`）和磁盘空间。`degraded` 表示媒体卷不可
用；API 会继续响应，且不会陷入重启循环。

## Doctor 与 plan

```bash
python3 scripts/provision.py doctor --env prod
python3 scripts/provision.py plan   --env prod
```

`doctor` 检查可执行文件、凭据、kubeconfig 和插件。`plan` 生成
`render.yaml`，包含 Helm 清单和 Terraform 计划。

## E2E

`scripts/e2e.py` 针对任意实例覆盖首次使用路径：

```bash
python3 scripts/make_sample.sh /tmp/moving.mp4
python3 scripts/e2e.py --token "$OJU_SETUP_TOKEN" \
  --video /tmp/moving.mp4 --log-reads 6
```

| 步骤 | 验证内容 |
|---|---|
| health / setup / login | API、令牌、会话和 CSRF |
| 简单上传 | `POST /videos/upload` multipart |
| 分块上传 | `init` → `PUT parts` → `complete` |
| 预签名上传 | API key → 签名 URL → `complete` |
| 分析 | Worker 从存储下载、运行 OpenCV 并完成任务 |
| 任务日志 | 在 2 个副本下 `GET /jobs/{id}/log` |
| 媒体 | 流、缩略图、事件、缩略图和片段 |
| 速率限制 | N 次登录尝试后返回 429（可选） |

:::note
仅使用合成媒体。`make_sample.sh` 生成一个暗色场景中移动的方块；切勿将真实
素材或客户数据纳入版本控制。
:::

## CI 矩阵

CI 在 `kind` 集群中运行 E2E，包含两个 API 副本、Postgres 和 MinIO：

- Hook Job 中的迁移；
- 任务日志从对象存储提供；
- 在 `OJU_RATE_LIMIT_BACKEND=postgres` 下共享速率限制；
- multipart 上传的最小分片为 5 MiB。

## CPU 与 VAAPI 基准测试

参考片段 1280×720、H.264、5 分钟：

| 流水线 | CPU | VAAPI | 提升 |
|---|---:|---:|---:|
| 解码 + 1 fps + 640×360 + pipe | 29.13 秒 | 11.79 秒 | 2.47× |
| 完整分析器 | 39.58 秒 | 16.69 秒 | 2.37× |
| 检测到的事件 | 2 | 2 | 相同 |

当设备存在时，`auto` 解码器对 H.264/H.265 优先使用 VAAPI，并自动回退到 CPU。
H.264 代理仍然采用 remux（`-c:v copy`），不进行编码。

## 亮度过滤器

全局亮度变化（日出时红外 → 彩色、灯光开启）通过均值和差异比率检测。该帧会
被丢弃并重置背景，避免产生持续数分钟的误报事件。

## 中点缩略图

缩略图使用事件中点，并在 URL 中使用 `?v=mid`，同时设置
`Cache-Control: no-cache`。`scripts/backfill_thumbnails.py` 可以重新生成现有
缩略图，而无需重新分析视频。

## 验收清单

- [ ] `/api/health` 正常
- [ ] 登录和 CSRF 正常
- [ ] 简单、分块和预签名上传正常
- [ ] 任务完成且日志可读
- [ ] 流对 `Range` 返回 `206`
- [ ] 事件具有缩略图和片段
- [ ] 签名 URL 可在浏览器中打开
- [ ] Webhook 以有效签名投递
- [ ] 保留任务执行并记录数量

## 下一步

- [按云平台验证](/provisioning/verification/)
- [备份](/operations/backup/)
