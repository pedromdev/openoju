---
title: 测试与 CI
description: 测试套件、合成夹具和 GitHub Actions 任务。
---

## 后端

```bash
make test
# ou
PYTHONPATH=backend .venv/bin/python -m pytest backend/tests -q
```

测试套件覆盖认证、CSRF、租户隔离、API key、上传、分析、缩略图、Webhook、
保留和 DSR。SQLite 仅用于测试；生产环境使用 Postgres。

视频夹具使用 `ffmpeg lavfi` 生成——仓库中不包含任何真实素材。

## 前端

```bash
cd frontend && npm test
cd frontend && npm run build
```

组件测试和生产构建在 CI 中运行。

## 脚本

```bash
pytest scripts/tests -q
```

部署配置向导有独立的测试，其中包括在工作流引用云凭据时失败的防护检查。

## CI

`.github/workflows/ci.yml` 运行：

| 任务 | 验证内容 |
|---|---|
| `backend` | 安装 FFmpeg 后运行 pytest |
| `storage-azurite` | 通过 Azurite 与 Azure Blob 集成 |
| `frontend` | Angular 测试和构建 |
| `chart` | `helm lint`、`helm template`、kubeconform |
| `terraform` | 对各栈运行 `terraform validate` |
| `wizard` | `provision.py` 测试 |
| `e2e` | `kind` 集群，包含 2 个 API 副本、Postgres 和 MinIO |

E2E 使用 `scripts/e2e.py`：健康检查、设置、登录、简单上传、分块上传、
预签名、分析、任务日志和媒体。该测试覆盖多节点 Kubernetes 的回归问题。

## 云凭据

CI **不**使用真实凭据。云端验证在本地进行：

```bash
./scripts/cloud-setup.sh --cloud aws
./scripts/cloud-e2e.sh aws val
```

文件位于 `.secrets/`（700/600，已被 gitignore）。

## 文档

`docs.yml` 工作流运行 `astro check`、`npm run build`（包含内部链接校验），并
发布到 GitHub Pages。翻译状态以警告形式报告，不会阻塞。

## 下一步

- [贡献指南](/development/contributing/)
- [验证](/operations/validation/)
