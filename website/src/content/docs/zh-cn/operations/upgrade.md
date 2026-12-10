---
title: 升级
description: 更新应用、运行迁移并在不丢失数据的情况下完成验证。
---

## 开始之前

1. 阅读目标版本的 `CHANGELOG.md`。
2. 备份 Postgres 和对象存储。
3. 检查是否存在破坏性迁移或变量变更。

## Docker Compose

```bash
docker compose pull
docker compose run --rm api alembic upgrade head
docker compose up -d
```

## Kubernetes

Chart 已在 Hook Job 中运行 `alembic upgrade head`。更新镜像和 values：

```bash
helm upgrade openoju deploy/helm/openoju \
  --namespace openoju \
  -f deploy/helm/openoju/values.yaml \
  --set image.tag=vX.Y.Z
```

跟踪发布进度：

```bash
kubectl -n openoju rollout status deploy/openoju-openoju
kubectl -n openoju logs job/openoju-openoju-migrate
```

## 升级后验证

```bash
curl -fsS https://openoju.example.com/api/health
```

- 登录；
- 上传一个小视频并等待分析完成；
- 确认 Webhook 和保留功能仍然正常；
- 监控错误 24 小时。

## 回滚

- 回退镜像标签。
- 破坏性迁移需要从备份恢复；本项目的迁移默认是增量式的。
- 切勿重复使用已使用过的 `OJU_SETUP_TOKEN`。
- 如果迁移 Hook 失败，请在重试之前删除 Job：

```bash
kubectl -n openoju delete job openoju-openoju-migrate --ignore-not-found
```

## 兼容性

- API 版本为 `/api/v1`，在同一主版本内保持兼容。
- 环境变量变更会记录在变更日志中。
- `OJU_` 前缀已在一次已完成的破坏性变更中取代 `CAMERA_`。

## 下一步

- [备份](/operations/backup/)
- [验证](/operations/validation/)
