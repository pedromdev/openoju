---
title: Incident response
description: Detection, containment, notification, and post-incident.
---

## Objective

Detect, contain, eradicate, recover from, and communicate incidents affecting the
confidentiality, integrity, or availability of personal data.

## Classification

| Severity | Example | Triage deadline |
|---|---|---:|
| Critical | confirmed cross-tenant leak, unauthorized administrative access | immediate |
| High | exposed credential, webhook with SSRF, accessible backup | 1 hour |
| Medium | retention failure, missing log, permission error | 1 business day |
| Low | blocked login attempt, scanner noise | 5 business days |

## Flow

1. **Detect** — alert, report, or audit.
2. **Record** — open an incident with UTC date/time, reporter, affected systems,
   organizations, and potentially affected data subjects.
3. **Contain** — revoke sessions/API keys, block IPs, disable endpoints, rotate
   secrets.
4. **Assess risk** — data nature, volume, reversibility, risk of relevant harm.
5. **Eradicate** — fix the root cause, apply patch and migration.
6. **Recover** — restore a tested backup and validate integrity.
7. **Notify** — ANPD within 3 business days of becoming aware; supplement within
   20 business days; data subjects when there is relevant risk.
8. **Post-incident** — lessons learned, update RIPD/ROPA, and new controls.

## Evidence

- Preserve logs and snapshots before any cleanup.
- Record the chain of custody.
- Do not record video content in tickets.
- Store evidence in a location with restricted access.

## Notification to the ANPD

Minimum template:

- controller and data protection officer;
- incident description;
- affected data and data subjects;
- technical and security measures;
- risks and mitigations;
- communication measures for data subjects.

## Contacts

- Data protection officer (DPO):
- Technical lead:
- Legal:
- Infrastructure:

## Testing

- Annual cross-tenant leak simulation.
- Backup restore test.
- Review of exposed credentials.

## Next steps

- [RIPD](/security/ripd/)
- [Marco Civil](/security/marco-civil/)
