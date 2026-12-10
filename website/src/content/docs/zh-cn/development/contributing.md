---
title: 贡献指南
description: 开发环境设置、PR 规范和必须通过的测试。
---

## 环境设置

要求：Python 3.12+、Node.js 24+、Docker 和 FFmpeg。

```bash
make install
cp .env.example .env
# edite .env
make test
```

单独运行后端：

```bash
PYTHONPATH=backend .venv/bin/uvicorn app.main:app --reload --port 8000
```

前端：

```bash
cd frontend && npm start
```

## 提交 PR 之前

- 运行 `make test` 和 `cd frontend && npm test`（或 `npm run build`）。
- 为行为变更添加测试。安全和组织隔离相关的变更必须提供测试，证明跨租户访问
  返回 404。
- 保持 `/api/v1` 下的 API 在同一主版本内兼容。
- 切勿提交密钥、真实摄像头素材或个人数据。测试夹具必须为合成数据。
- 对用户可见的变更，请更新 `CHANGELOG.md`。
- 迁移应尽可能采用增量式并可回滚。

## 提交

使用约定式提交：`feat:`、`fix:`、`docs:`、`test:`、`refactor:` 和
`chore:`。

## 文档

站点位于 `website/`，发布到 GitHub Pages：

```bash
cd website
npm ci
npm run dev        # preview local
npm run check      # tipos e links
npm run build      # build de produção
```

- 内容位于 `website/src/content/docs/`。
- PT-BR 是根语言区域；EN 位于 `en/`，ZH 位于 `zh-cn/`，路径相同。
- 内部绝对链接（`/getting-started/overview/`）在构建时会自动加上 base path。
- 未翻译的页面会回退并显示提示。
- 截图只能来自合成演示（`scripts/screenshots/`）；切勿使用真实素材。

## 安全

不要为漏洞创建公开 issue。请遵循 `SECURITY.md`。

## 许可证

贡献即表示你同意你的贡献按 Apache-2.0 许可授权。

## 下一步

- [测试与 CI](/development/testing/)
- [变更日志](/project/changelog/)
