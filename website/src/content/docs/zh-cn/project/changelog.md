---
title: 变更日志
description: 按版本记录重要变更，采用 Keep a Changelog 格式。
---

完整历史见
[`CHANGELOG.md`](https://github.com/pedromdev/openoju/blob/main/CHANGELOG.md)。
项目遵循 [Keep a Changelog](https://keepachangelog.com/pt-BR/1.1.0/) 和
[语义化版本](https://semver.org/lang/pt-BR/)。

## 未发布

### 新增

- 三语文档（pt-BR、en、zh-CN）发布在 GitHub Pages。
- Kubernetes 部署配置：加固 Chart（PDB、NetworkPolicy、带 IRSA/Workload
  Identity 的 ServiceAccount、`helm test`）以及 `minimal`、`onprem`、`aws`、
  `gcp`、`azure` 和 `magalu` 预设。
- 向导 `scripts/provision.py`（`init`、`doctor`、`render`、`plan`、`apply`、
  `destroy`）。
- 面向 AWS、GCP、Azure 和 Magalu Cloud 的 Terraform 栈。
- `scripts/e2e.py` 以及 CI 中使用 `kind` 集群的 `e2e` 任务。
- Postgres 和 MinIO 可作为 Chart 的可选 StatefulSet。

### 变更

- 产品更名为 **OpenOju**；环境前缀 `CAMERA_` → `OJU_`
  （**破坏性变更**）。
- Cookie 更名为 `openoju_session`、`openoju_csrf` 和
  `openoju_oidc_state`。
- API key 从 `cam_<prefix>_<secret>` 改为 `oju_<prefix>_<secret>`。
- 迁移在 Hook Job 中运行，而非 API 启动时。
- 当 `OJU_STORAGE_BACKEND=s3` 时，任务日志写入对象存储。
- 使用 S3 后端时，multipart 上传直接写入存储桶。
- `OJU_RATE_LIMIT_BACKEND=postgres` 在副本之间共享窗口。
- Docker Compose 被记录为本地开发环境。

### 修复

- 当媒体卷不可用时，`/api/health` 返回 `degraded`，而不是进入重启循环。
- 当访问来自 IRSA/Workload Identity 时，`boto3` 不会收到空凭据。
- 媒体路径已更新为新的媒体根目录。
- `og:image` 和 `twitter:image` 使用绝对 URL。

## 版本

`v*` 标签会将镜像发布到 `ghcr.io/pedromdev/openoju`。日期和详细信息请参阅
完整文件。

## 下一步

- [许可证](/project/license/)
- [贡献指南](/development/contributing/)
