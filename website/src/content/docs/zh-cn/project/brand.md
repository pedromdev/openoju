---
title: 品牌
description: 名称、标语、色板、资产和文化界限。
---

## 名称

**OpenOju** — `Open`（开源、睁开的眼睛）+ `Ojú`，约鲁巴语中表示**眼睛、脸、
观察者**的词。该名称不是 orixá 的名字，也不代表宗教活动。

| 场景 | 形式 |
|---|---|
| 产品、UI、标题 | `OpenOju` |
| Slug、包、镜像、路径 | `openoju` |
| 环境变量 | `OJU_` |
| 容器 | `openoju-api`、`openoju-worker`、`openoju-dispatcher`、`openoju-maintenance` |

仓库：`github.com/pedromdev/openoju`。
镜像：`ghcr.io/pedromdev/openoju`。

## 标语

- PT-BR: **Olhos abertos para o que a câmera viu.**
- EN: **Open eyes on what the camera saw.**

简短描述：

> Self-hosted, open-source review of motion events from security cameras.
> Multi-tenant, SSO, API keys, S3 storage and LGPD-ready audit.
>
> 自托管、开源的安防摄像头移动事件复核平台。支持多租户、SSO、API key、
> S3 存储以及面向 LGPD 的审计。

## 文化界限

- 不得使用仪式图像、项链、orixá 工具或神圣符号。
- 不得将产品与精神保护或宗教隐喻关联。
- 保持符号抽象：几何镜头，不带睫毛或细致虹膜。
- 在公开材料中，请附上以下说明：

> **关于名称** — *Ojú* 是约鲁巴语中表示“眼睛”或“脸”的词。该名称是对细致
> 观察这一理念的文化引用，与 orixás 或宗教活动无关。

## 色板

| Token | Hex | 用途 |
|---|---|---|
| Ink | `#0B1220` | 主背景、图标背景 |
| Slate | `#1E293B` | 表面、边框 |
| Emerald | `#34D399` | 主色、镜头环 |
| Amber | `#FBBF24` | 检测到的事件 |
| Mist | `#E2E8F0` | 主文本 |

文档在浅色和深色主题中使用相同的色板。

## 资产

| 文件 | 用途 |
|---|---|
| `logo-mark.svg` | 深色背景用符号 |
| `logo-mark-light.svg` | 浅色背景用符号 |
| `logo-lockup.svg` | 符号 + 文字标识 |
| `logo-lockup-card.svg` | 用于 README 和演示的卡片 |
| `social-preview.png` | `og:image` 和社交预览 |

资产位于 `docs/assets/brand/` 和 `website/src/assets/brand/`。

## 字体排印

文字标识使用 Inter（或系统无衬线字体）。不要更改符号与文字之间的间距，也不要
将文字标识重新放入环内。

## 下一步

- [许可证](/project/license/)
- [变更日志](/project/changelog/)
