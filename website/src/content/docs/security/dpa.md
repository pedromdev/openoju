---
title: DPA
description: Modelo de acordo de tratamento de dados entre controladora e operadora.
---

> Modelo para uso entre controladora e operadora. Revisão jurídica obrigatória.

## Partes

- Controladora: ______________________
- Operadora: ______________________
- Encarregado da controladora: ______________________
- Encarregado da operadora: ______________________

## 1. Objeto

A operadora tratará dados pessoais estritamente para operar a instância
self-hosted do OpenOju, conforme instruções documentadas da controladora.

## 2. Escopo e finalidade

- Dados: imagens de vídeo, metadados de eventos, logs de acesso e auditoria,
  dados de usuários e membros.
- Finalidade: segurança patrimonial e gestão de acesso.
- Duração: vigência do contrato principal.

## 3. Obrigações da operadora

- Tratar apenas conforme instruções.
- Garantir confidencialidade e treinamento de pessoal.
- Implementar medidas técnicas e administrativas de segurança.
- Auxiliar no atendimento a titulares.
- Notificar incidentes em até 24 horas após o conhecimento.
- Não subcontratar sem autorização.
- Manter registro de operações.
- Eliminar ou devolver dados ao término, salvo obrigação legal.

## 4. Subprocessadores

- Lista inicial: infraestrutura de hospedagem, Cloudflare, MinIO/S3, e-mail,
  provedor OIDC.
- Novos subprocessadores exigem aviso prévio e direito de objeção.

## 5. Transferência internacional

- Avaliar mecanismos contratuais e país de destino.

## 6. Segurança

- TLS em trânsito.
- Controle de acesso por função.
- Logs de acesso e auditoria.
- Backup e teste de restore.
- Gestão de vulnerabilidades.

## 7. Auditoria

- Direito de auditoria mediante aviso prévio e escopo razoável.

## 8. Incidentes

- Notificação à controladora em até 24 horas.
- Suporte na comunicação à ANPD e aos titulares.

## 9. Término

- Devolução ou eliminação segura.
- Certificado de descarte quando solicitado.

## 10. Foro e lei aplicável

- Lei brasileira; foro da comarca de ______________________.

## Próximos passos

- [Subprocessadores](/security/subprocessors/)
- [Resposta a incidentes](/security/incident-response/)
