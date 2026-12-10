---
title: On-premises
description: Install on k3s, RKE2, or Talos with embedded Postgres and MinIO.
---

Tested with k3s; the steps apply to RKE2, Talos, and kubeadm.

## Prerequisites

- Cluster with at least 3 nodes (API + worker + database) or 1 node for a lab.
- `storageClass` for `ReadWriteOnce` volumes (local-path, Longhorn, ceph).
- `ingress-nginx` and `cert-manager` for TLS.
- Worker nodes with `/dev/dri` for VAAPI.

## Bootstrap with k3s

The `deploy/onprem/k3s/cloud-init.yaml` file installs k3s, MetalLB,
ingress-nginx, cert-manager, and creates `/srv/openoju`. Adjust the MetalLB IP
before using it.

Use the file as *user data* for the VPS or install manually:

```bash
curl -sfL https://get.k3s.io | sh -s - server \
  --write-kubeconfig-mode 644 --disable traefik

kubectl apply -f https://raw.githubusercontent.com/metallb/metallb/main/config/manifests/metallb-native.yaml

helm repo add ingress-nginx https://kubernetes.github.io/ingress-nginx
helm install ingress-nginx ingress-nginx/ingress-nginx \
  -n ingress-nginx --create-namespace
```

## Installation

```bash
python3 scripts/provision.py init --env onprem --target onprem
python3 scripts/provision.py plan  --env onprem
python3 scripts/provision.py apply --env onprem
```

The preset enables embedded Postgres and MinIO, VAAPI, and an Ingress with TLS.

## VAAPI

The chart mounts `/dev/dri` via `hostPath` and adds `supplementalGroups: [110]`.
Confirm the device group on the node:

```bash
stat -c '%g' /dev/dri/renderD128
```

Adjust `vaapi.groupAdd` if the value is not 110.

## Public MinIO

Signed URLs use `OJU_S3_ENDPOINT`, so MinIO must be resolvable by the browser. The
preset creates an Ingress at `s3.<domain>`; DNS must point to the same entry point
as the API.

## Backup

- Postgres: `kubectl exec` + `pg_dump` in a CronJob or PVC backup.
- MinIO: `mc mirror` to an external bucket.
- Secret: copy to a separate vault.

## Next steps

- [Backup](/operations/backup/)
- [Kubernetes and Helm](/operations/kubernetes/)
