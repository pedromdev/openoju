---
title: 备份
description: 通过经过测试的恢复流程保护 Postgres、对象存储和密钥。
---

OpenOju 备份包括三部分：数据库、媒体和配置。三者必须纳入同一恢复计划。

## Postgres

使用 libpq URL（不带 SQLAlchemy 的 `+psycopg` 后缀）：

```bash
pg_dump "$PG_DATABASE_URL" -Fc -f backup-openoju-$(date +%F).dump
```

恢复到空数据库：

```bash
pg_restore -d "$PG_DATABASE_URL" --clean --if-exists \
  backup-openoju-YYYY-MM-DD.dump
```

如果 Postgres 运行在容器中：

```bash
docker exec -i <container> pg_dump ... > backup.dump
docker exec -i <container> pg_restore ... < backup.dump
```

## MinIO / S3

```bash
mc alias set openoju https://s3-openoju.example.com \
  "$OJU_S3_ACCESS_KEY" "$OJU_S3_SECRET_KEY"
mc mirror --preserve openoju/openoju ./backup-minio
```

恢复：

```bash
mc mirror --preserve ./backup-minio openoju/openoju
```

使用 Azure Blob 时，请使用 `az storage blob download-batch` 或等效的存储镜像
工具。

## 配置

- 将 `.env`（权限 600）或 Kubernetes Secret 保存在独立保险库中。
- 更换 `OJU_SECRET_KEY` 会使会话和 API key 失效。
- 解密 Webhook 和 IdP 密钥需要 `OJU_FERNET_KEY`。
- 向导生成的 `answers.yaml`、`values.yaml` 和 `outputs.json` 应纳入环境保险库
  的版本管理。

:::caution
没有 `OJU_FERNET_KEY` 将无法恢复 Webhook 和 OIDC 密钥。没有
`OJU_SECRET_KEY`，所有现有会话和 API key 都会失效。
:::

## 建议的 RPO/RTO

| 项目 | 频率 | RPO |
|---|---|---|
| Postgres | 每日 | 24 小时 |
| MinIO/S3 | 每日 | 24 小时 |
| 配置 | 每次变更 | 即时 |

每季度在隔离环境中测试恢复。未经测试的备份不算备份。

## 恢复顺序

1. 恢复 Secret/配置。
2. 恢复 Postgres。
3. 恢复对象存储。
4. 启动 API、Worker、Dispatcher 和维护任务。
5. 验证 `/api/health`、登录以及一个包含事件的视频。

## 下一步

- [升级](/operations/upgrade/)
- [验证](/operations/validation/)
