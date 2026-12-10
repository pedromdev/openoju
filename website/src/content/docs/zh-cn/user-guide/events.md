---
title: 事件与复核
description: 了解分析如何生成事件，以及如何复核每个事件。
---

**事件**是分析检测到的一段移动区间。事件保存开始与结束时间、评分、边界框、
缩略图、片段以及人工复核结果。

:::note
OpenOju 界面目前仅提供葡萄牙语版本。本页截图显示的是葡萄牙语界面。
:::

![带时间线和事件的视频详情](/screens/video-detail.png)

*视频详情：播放器、时间线和事件列表。*

## 分析如何工作

Worker 按 `OJU_SAMPLE_FPS`（默认 1 fps）采样帧，并将图像缩小到
`OJU_ANALYSIS_WIDTH`（640 px）。对每一帧：

1. 应用[摄像头配置](/user-guide/camera-profiles/)中的掩码；
2. 使用 MOG2 计算前景，并计算帧间差分；
3. 检测全局亮度变化（红外、日出、灯光），重置背景而不生成事件；
4. 通过形态学操作去除噪声；
5. 计算评分和最大连通分量；
6. 通过迟滞、合并和最短持续时间将帧聚合为事件。

这种亮度抑制避免了日出时从红外切换到彩色画面这一典型误报。

## 每个事件包含什么

| 字段 | 描述 |
|---|---|
| `start_s` / `end_s` | 从视频开始算起的秒数区间 |
| `start_wallclock` | 容器/OSD 时间戳（如可用） |
| `score` | 检测置信度峰值 |
| `bbox` | 峰值帧中的最大连通分量 |
| thumbnail | 事件**中点**的帧 |
| clip | 事件前后的短 MP4 片段 |
| status | 待处理、已确认或已丢弃 |

中点缩略图展示移动过程中最具代表性的时刻，而不是移动开始的第一帧。

## 复核

在视频的事件列表中：

- **播放** 将播放器定位到事件开始处。
- **片段** 打开该片段的 MP4。
- **确认** 将事件标记为已复核且相关。
- **丢弃** 将其标记为误报。

复核需要 `events.review` 权限，并会生成审计记录。

:::tip
运维团队通常先复核评分较高、持续时间较长的事件。打开每个事件之前，使用
列表过滤器减少数量。
:::

## 重新处理

如果更改了配置或分析设置，请在视频详情中使用 **重新分析**。新的任务会加入
队列，完成后旧事件会被替换。

重新分析不会复制视频：按 SHA-256 的去重仍然有效。

## 队列与进度

- 任务存放在 Postgres 中，并通过 `SKIP LOCKED` 消费，允许运行多个 Worker。
- 进度通过 SSE（`/jobs/{id}/events`）推送到浏览器。
- 任务日志由 `/jobs/{id}/log` 提供；使用 S3 存储时，日志位于对象存储中，
  可从任意 API 副本读取。
- 拥有 `jobs.cancel` 权限的用户可以取消任务。

## Webhook

事件创建时，事务性 Outbox 记录 `event.created`。分析结束时记录
`analysis.completed` 或 `analysis.failed`。Dispatcher 使用 HMAC 和重试投递
Webhook。契约见 [Webhook](/reference/webhooks/)。

## 下一步

- [摄像头配置](/user-guide/camera-profiles/)
- [Webhook](/reference/webhooks/)
- [保留与丢弃](/security/retention/)
