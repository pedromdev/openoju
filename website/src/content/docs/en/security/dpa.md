---
title: DPA
description: Data processing agreement template between controller and processor.
---

> Template for use between controller and processor. Legal review is mandatory.

## Parties

- Controller: ______________________
- Processor: ______________________
- Controller's data protection officer: ______________________
- Processor's data protection officer: ______________________

## 1. Purpose

The processor will process personal data strictly to operate the self-hosted
OpenOju instance, according to the controller's documented instructions.

## 2. Scope and purpose

- Data: video images, event metadata, access and audit logs, user and member
  data.
- Purpose: property security and access management.
- Duration: term of the main agreement.

## 3. Processor obligations

- Process only according to instructions.
- Ensure confidentiality and staff training.
- Implement technical and administrative security measures.
- Assist with data subject requests.
- Notify incidents within 24 hours of becoming aware.
- Do not subcontract without authorization.
- Keep a record of operations.
- Delete or return data upon termination, unless there is a legal obligation.

## 4. Subprocessors

- Initial list: hosting infrastructure, Cloudflare, MinIO/S3, email, OIDC
  provider.
- New subprocessors require prior notice and a right to object.

## 5. International transfer

- Assess contractual mechanisms and destination country.

## 6. Security

- TLS in transit.
- Role-based access control.
- Access and audit logs.
- Backup and restore testing.
- Vulnerability management.

## 7. Audit

- Right to audit upon prior notice and within a reasonable scope.

## 8. Incidents

- Notification to the controller within 24 hours.
- Support in notifying the ANPD and data subjects.

## 9. Termination

- Return or secure deletion.
- Disposal certificate when requested.

## 10. Jurisdiction and governing law

- Brazilian law; jurisdiction of the district of ______________________.

## Next steps

- [Subprocessors](/security/subprocessors/)
- [Incident response](/security/incident-response/)
