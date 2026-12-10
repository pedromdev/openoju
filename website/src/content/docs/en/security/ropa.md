---
title: ROPA
description: Record of personal data processing operations.
---

> Template. Fill in one row per processing operation. This is not legal advice.

| Field | Content |
|---|---|
| Organization / controller | |
| Processor / deployer | |
| Processing name | Security camera monitoring |
| Purpose | Property security and protection of people and assets |
| Legal basis | Legitimate interest (LGPD art. 7, IX) |
| Data subject categories | Employees, visitors, third parties, passersby |
| Data categories | Video image, time, location, motion metadata |
| Sensitive data | Unintentional; there is no biometrics or facial recognition |
| Source | IP cameras / files uploaded by operators |
| Processors/subprocessors | Cloudflare, OIDC provider, MinIO/S3, email, webhooks |
| International transfer | Assess according to the provider |
| Retention | Media 30 days; metadata 12 months; logs per policy |
| Security measures | TLS, RBAC, per-organization isolation, audit/access logs, backup |
| Data subject rights | Public form; 15-day deadline |
| Impact assessment | RIPD when at scale or high risk |
| Owner | DPO |
| Last review | |

## Notes

- Encryption at rest (LUKS/SSE) is deferred; record it in the risk register.
- The application is an internal processor when used by the company itself.
- When offered to third parties, each organization is the controller and the
  deployer is the processor; a DPA is mandatory.

## Next steps

- [RIPD](/security/ripd/)
- [DPA](/security/dpa/)
- [Subprocessors](/security/subprocessors/)
