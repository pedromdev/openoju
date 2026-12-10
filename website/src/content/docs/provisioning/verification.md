---
title: Verificação por nuvem
description: Checklist de primeira execução e status de validação por provedor.
---

Use este checklist na primeira execução de um ambiente e registre o resultado.
O objetivo é provar que banco, storage, ingress e análise funcionam de ponta a
ponta antes de liberar para uso.

## Antes do apply

```bash
python3 scripts/provision.py doctor --env <env>
python3 scripts/provision.py plan   --env <env>
```

Revise:

- [ ] `terraform plan` sem `destroy`/`replace` inesperado
- [ ] CIDR da VPC não colide com a rede local
- [ ] nome do bucket é único na conta
- [ ] `render.yaml` mostra `OJU_S3_CREATE_BUCKET: "false"`
- [ ] `render.yaml` mostra `OJU_RATE_LIMIT_BACKEND: postgres` com 2+ réplicas
- [ ] limites de cota de vCPU comportam os node pools

## Depois do apply

```bash
kubectl -n <ns> get pods
kubectl -n <ns> get jobs
helm test <release> -n <ns>
kubectl -n <ns> logs deploy/<release>-openoju-api --tail=100
```

- [ ] pods `Ready`; Job de migrations `Complete`
- [ ] `/api/health` responde `ok`
- [ ] setup inicial aceito com o token do Secret
- [ ] login local funciona
- [ ] upload de 5 MB conclui
- [ ] job de análise conclui
- [ ] `/api/v1/jobs/{id}/log` responde
- [ ] URL assinada do objeto abre no navegador (CORS + DNS)
- [ ] `terraform destroy` limpa tudo

## Comandos por provedor

### AWS

```bash
aws eks update-kubeconfig --name <cluster> --region <region>
kubectl get ingress -n <ns>   # ADDRESS do ALB
aws s3api get-bucket-cors --bucket <bucket>
aws rds describe-db-instances --db-instance-identifier <id> \
  --query 'DBInstances[0].Endpoint'
```

### GCP

```bash
gcloud container clusters get-credentials <cluster> --region <region>
gcloud sql instances describe <instancia> --format='value(connectionName)'
gcloud storage buckets describe gs://<bucket> --format='value(cors_config)'
```

### Azure

```bash
az aks get-credentials -g <rg> -n <cluster>
az postgres flexible-server show -g <rg> -n <server> \
  --query fullyQualifiedDomainName
kubectl get ingress -n <ns>
```

### Magalu

```bash
mgc kubernetes cluster list
mgc dbaas instances list
mgc object-storage buckets list
kubectl get svc -n <ns>
```

## Status de validação

| Alvo | Status | Observações |
|---|---|---|
| AWS | validado | EKS + RDS + S3 via IRSA, 2 réplicas de API, E2E e `helm test` verdes; cota de 5 vCPU exigiu nós reduzidos |
| GCP | validado | GKE zonal + Cloud SQL `db-f1-micro` + GCS interop; billing reaberto e plugin de auth obrigatório |
| Azure | validado | AKS + Flexible Server + Blob nativo com staged blocks e SAS; Workload Identity no pod |
| Magalu | experimental | MKE + Object Storage + Postgres embutido; DBaaS privado e provider 0.56 com falha no PUT pós-create |
| On-premise | validado | k3s com Postgres e MinIO embutidos, VAAPI e ingress TLS |

## Registro

Mantenha um registro por ambiente com data, alvo, resultado e pendências. Não
inclua segredos nem dados de clientes no registro público.

## Próximos passos

- [Wizard](/provisioning/wizard/)
- [Validação operacional](/operations/validation/)
