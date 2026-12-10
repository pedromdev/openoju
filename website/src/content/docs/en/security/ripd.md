---
title: RIPD
description: Data protection impact assessment for camera operations.
---

> Template. Prepare it before operating cameras at scale or in sensitive areas.

## 1. Identification

- Controller:
- Processor/deployer:
- Data protection officer (DPO):
- Assessment date:
- Version:

## 2. Description of processing

- Video capture of common/property areas.
- Generation of motion events, clips, and thumbnails.
- Human review of events.
- Automated retention and disposal.

## 3. Necessity and proportionality

- Filmed areas and the purpose of each camera.
- Less invasive alternatives considered.
- Measures to avoid capturing private areas.
- Privacy masks applied in the camera profile.
- No audio, biometrics, or facial recognition by default.

## 4. Identified risks

| Risk | Likelihood | Impact | Mitigation |
|---|---|---|---|
| Unauthorized access to videos | Medium | High | RBAC, secure session, audit logs |
| Cross-tenant leak | Low | High | per-org isolation and tests |
| Excessive retention | Medium | Medium | automatic purge and legal hold |
| Capture of private areas | Medium | High | positioning and masks |
| Third-party access | Low | High | DPA, assessed subprocessors |
| Lack of encryption at rest | Medium | High | LUKS/SSE documented as an open item |

## 5. Measures and safeguards

- TLS mandatory.
- `HttpOnly` session + CSRF; API keys with hash and scope.
- Logical isolation per organization.
- Access and audit logs.
- Protected backup and tested restore.
- Operator training.
- Published camera notice and privacy policy.

## 6. Consultation with data subjects

- Service channel:
- Public form:
- Response deadline: 15 days.

## 7. Conclusion

- Residual risk:
- DPO approval:
- Scheduled review:

## Next steps

- [ROPA](/security/ropa/)
- [Retention policy](/security/retention/)
