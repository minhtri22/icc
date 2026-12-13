# ICC F5 DL01 D5 — Operator-local technical qualification receipt V01

Date: 2026-12-13. Parent: CP84. Scope: technical qualification only; no scientific dispatch.
Qualified candidate: 0ad6b345889ae13ff8c48184755eabc8b064353c (research/f5-dl01-d5-gradient-alignment-v01).
Machine-1, project ICC. Operator-local PowerShell run; not recovery of prior Native Core submit.
Evidence path: diagnostics/ICC_D5_QUALIFICATION_OPERATOR_20261213_232934_397.log
Evidence SHA-256: 12bab6b9fc3f18797bfb45f023d0644521d6bfbe1b8c08ea30888d6b1565fb91
Author read exact log through Ordinary Native Core task_read_file, EOF true; UTF-16LE textual records decoded; SHA-256 returned by remote matched operator. Four distinct PASS records plus final QUALIFICATION_PASS. Elapsed 0.4369999999180436 s; Python 3.12.10.

| Obligation | Disposition |
|---|---|
| Q01 six logit cotangents, finite difference | PASS |
| Q02 operator-only control, centering adjoint | PASS |
| Q03 native teacher logit, CE, gradient parity, immutable fixture weights | PASS |
| Q04 six objectives, per-block directional derivatives | PASS |
| Historical custody and restore parity | PASS, 18/18 weight/panel members, 15 unique weight digests |
| Local TRAIN roster | 512 rows |
| Functional pairs | 320 operand, 480 operator, 64 role-order |
| Invariance controls | 512 nuisance, 256 serialization |
| Scientific forward/backward, optimizer updates | 0/0/0 |

Exact source SHA-256:
- Evaluator docs/ICC_F5_DL01_D5_FUNCTIONAL_GRADIENT_ALIGNMENT_V01.py: a553f692e0fc8dacc4a55cc63704457ffb331d6879d7eb203644b97b51e7cd13
- Fixture docs/test_ICC_F5_DL01_D5_FUNCTIONAL_GRADIENT_ALIGNMENT_V01.py: 781841f3577dd398c5aa7f0d795e69ccc28be21c6eb401f8ae9c3dbc962ba9c5
- Launcher docs/ICC_F5_DL01_D5_QUALIFY_V01.py: 627847f48bbb9baa70987037e2445548be6ed2ed8a8cb2ac9097e74fc4ed185f (previous exact Native CAS readback; operator preflight)
- mi01/model.py: bc2b8f7002b7965c42b679a2a7432dfb20b670d1fb28ca3a27c0c3a83fb6ac23
- mi01/verifier.py: cc810b7e0c45b5cc67ee1ec357fb642f57ba839f2876ab000d64dfe654601259

Prior Native submit operation icc-d5-qualification-v01-one-shot was FAILED_FINAL/LEASE_STALE/BEFORE_ADMISSION. No replacement Native job was dispatched. Operator-local technical run is separately identified and does not change that terminal disposition.

Technical qualification PASS_SCOPED. No rerun required for exact qualified sources. No scientific gradient result, no new scientific knowledge entry, no model/architecture change. 60 lineage entries preserved. Scientific runner/runtime binding and explicit scientific execution admission remain pending. No automatic scientific dispatch. CP84 remains last persisted scientific checkpoint at time of readback.
