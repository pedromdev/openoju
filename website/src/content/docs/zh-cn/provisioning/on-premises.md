---
title: 本地部署
description: 在 k3s、RKE2 或 Talos 上安装，使用内置 Postgres 和 MinIO。
---

已在 k3s 上测试；这些步骤同样适用于 RKE2、Talos 和 kubeadm。

## 前提条件

- 至少 3 个节点的集群（API + Worker + 数据库），或用于实验室的 1 个节点。
- 用于 `ReadWriteOnce` 卷的 `storageClass`（local-path、Longhorn、ceph）。
- 用于 TLS 的 `ingress-nginx` 和 `cert-manager`。
- Worker 节点具有 `/dev/dri` 以支持 VAAPI。

## 使用 k3s 引导

`deploy/onprem/k3s/cloud-init.yaml` 安装 k3s、MetalLB、ingress-nginx、
cert-manager 并创建 `/srv/openoju`。使用前请调整 MetalLB 的 IP。

将该文件用作 VPS 的 *user data*，或手动安装：

```bash
curl -sfL https://get.k3s.io | sh -s - server \
  --write-kubeconfig-mode 644 --disable traefik

kubectl apply -f https://raw.githubusercontent.com/metallb/metallb/main/config/manifests/metallb-native.yaml

helm repo add ingress-nginx https://kubernetes.github.io/ingress-nginx
helm install ingress-nginx ingress-nginx/ingress-nginx \
  -n ingress-nginx --create-namespace
```

## 安装

```bash
python3 scripts/provision.py init --env onprem --target onprem
python3 scripts/provision.py plan  --env onprem
python3 scripts/provision.py apply --env onprem
```

预设启用内置 Postgres 和 MinIO、VAAPI 以及带 TLS 的 Ingress。

## VAAPI

Chart 通过 `hostPath` 挂载 `/dev/dri` 并添加 `supplementalGroups: [110]`。
请在节点上确认设备的组：

```bash
stat -c '%g' /dev/dri/renderD128
```

如果该值不是 110，请调整 `vaapi.groupAdd`。

## 公开 MinIO

签名 URL 使用 `OJU_S3_ENDPOINT`，因此 MinIO 必须能被浏览器解析。预设会在
`s3.<domínio>` 创建 Ingress；DNS 必须指向与 API 相同的入口点。

## 备份

- Postgres：在 CronJob 中执行 `kubectl exec` + `pg_dump`，或备份 PVC。
- MinIO：使用 `mc mirror` 到外部存储桶。
- Secret：复制到独立保险库。

## 下一步

- [备份](/operations/backup/)
- [Kubernetes 与 Helm](/operations/kubernetes/)
