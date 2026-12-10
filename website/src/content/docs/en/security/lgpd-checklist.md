---
title: LGPD checklist
description: Minimum controls before operating cameras in production.
---

> Technical template. It does not replace legal advice. Adapt it to the
> deployer's context before publishing.

## Governance

- [ ] Data protection officer (DPO) appointed, with a public contact.
- [ ] Processing inventory (ROPA) up to date.
- [ ] Legal basis recorded: legitimate interest for property security.
- [ ] LIA (Legitimate Interest Assessment) signed.
- [ ] RIPD prepared when there is scale, high risk, or new purposes.
- [ ] Privacy policy published and versioned.
- [ ] Terms of use published.
- [ ] Camera notice posted at filmed locations.
- [ ] Contracts with operators and subprocessors (DPA).
- [ ] Public subprocessor list.

## Principles and purpose

- [ ] Specific purpose documented per organization.
- [ ] Minimization: recording only the necessary areas.
- [ ] No facial recognition, biometrics, or audio by default.
- [ ] Access restricted to those who need to operate/review.
- [ ] Per-organization segregation validated by tests.

## Data subject rights

- [ ] Public form available per organization.
- [ ] Identity verification flow defined.
- [ ] 15-day response deadline tracked.
- [ ] Export and deletion implemented with third-party redaction.
- [ ] Legal hold can suspend deletion with a recorded justification.
- [ ] All actions audited.

## Retention and disposal

- [ ] Media retention configured (30 days by default).
- [ ] Event metadata: 12 months.
- [ ] Access logs: 6 months.
- [ ] Audit logs: 12 months.
- [ ] Sessions: 30 days.
- [ ] Webhook deliveries: 30 days.
- [ ] Automatic purge routine monitored.
- [ ] Disposal evidence recorded.

## Security

- [ ] TLS in transit.
- [ ] Encryption at rest assessed; LUKS/SSE documented as an open item.
- [ ] Secrets out of the code, `.env` with 600 permissions.
- [ ] Backup tested and protected.
- [ ] Access control through local groups.
- [ ] Access and audit logs protected against tampering.
- [ ] Incident response plan reviewed.

## Third parties

- [ ] Cloudflare, OIDC provider, email, and webhooks mapped.
- [ ] International transfer assessed.
- [ ] DPA signed with each operator.
- [ ] Subprocessor security assessment recorded.

## Incidents

- [ ] Runbook published.
- [ ] Notification to the ANPD within 3 business days.
- [ ] Notification to data subjects when there is relevant risk.
- [ ] Incident log maintained.

## Next steps

- [ROPA](/security/ropa/)
- [RIPD](/security/ripd/)
- [Retention policy](/security/retention/)
