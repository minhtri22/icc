# ICC F5 DL01 D1 — Canonical scientific acceptance receipt V01

Date: 2026-12-11 (ICT). Operation: ICC_F5_DL01_D1_CANONICAL_SCIENTIFIC_SETTLEMENT. Parent CP71. Author settlement of Owner-approved distinct reviewer result; not a new scientific run.

## Authority and provenance
Owner explicitly confirmed Reviewer Rex performed D1 review in a session distinct from the D1 Author execution session and approved S02 as Owner-attested reviewer provenance. Owner accepted S01 PASS_SCOPED—CLOSED and R01–R07; approved D1 closure ACCEPTED_SCOPED_WITH_DISCLOSED_LIMITATIONS; authorized publication, append-only K01–K05 without duplication and checkpoint settlement. No cryptographic identity attestation, hard OS isolation or hard descendant exclusion is claimed. Reviewer final report dated 2026-12-11, supplied by Owner in conversation as Pasted text(20261211-154909).txt, recommended ACCEPTED_SCOPED_WITH_DISCLOSED_LIMITATIONS, zero identified material scientific residuals, S01 closed and S02 subject to Owner attestation. The present receipt records Owner-supplied reviewer findings and Owner decision, not a newly performed independent review by Author. Owner attestation resolves S02 under trusted scientific execution. No D1 rerun, G1 repetition, qualification, implementation or execution of G2 authorized.

## Exact evidence
Repository minhtri22/icc. CP71 canonical base 0331b927b400d4784a9ada0821e25c25e18eb079; prior lineage blob 4d2582481dd9e8cbe6f5617d5c58ec19a0bc99ae (48 entries).
- [D1 design](https://github.com/minhtri22/icc/blob/153d063a9d3d0574ec0363800b6484e4dd020afd/docs/ICC_F5_DL01_D1_MINIMAL_SCIENTIFIC_DESIGN_V01_VI.md): blob 436fafcce7dbf8c1cc7fb862205725c01d9e89c9.
- [Manifest](https://github.com/minhtri22/icc/blob/b54841e7e66288265272e7325b1211ac11d561c2/docs/ICC_F5_DL01_D1_EXECUTION_MANIFEST_V01.json): blob a9bea2ff4573548c9d9e1702ee665e9d90ce3556; SHA256 4b7d4b10906aaeab1245f75400dc7a4ad351721d5ba508f22b3a51d2465e657b.
- [Frozen source](https://github.com/minhtri22/icc/blob/bd773874b1aedc1ff562fe6bbaac057019771e3c/docs/ICC_F5_DL01_D1_FROZEN_DIAGNOSTIC_V01.py): blob 34eab9ebf6bc1377edfb706b82db51cf93fb7cf4; SHA256 93b3816aff3bc94fca683fc0db342da8316259dd4377a88b0478e1b6c5f73f42.
- [Actual receipt](https://github.com/minhtri22/icc/blob/006e4cc3c0c1faccfa41c45941dd07a36cb9981b/docs/ICC_F5_DL01_D1_ACTUAL_RECEIPT_V01.json): blob 0df45af1597e48d153ff18a8f68ea0e3894f01a9.
- Native result diagnostics/ICC_F5_DL01_D1_V01/result.json, SHA256 5da607814d38b3272b7365202889817bfb0772a93c3fe3fd6c738db23c3d6aa7; 74769 bytes; Reviewer reported exact match to embedded result_raw_text. Terminal 6512 SUCCEEDED exit 0, proxy rjob_06ece7e51ca2b05d2f21308a7442b61c, node job_a643e08c8029a41bcd6dcf7e22b34849; terminal read from CENTRAL_TERMINAL_CACHE, no cryptographic provenance assertion.

## Disposition
S01 PASS_SCOPED CLOSED; S02 OWNER_ATTESTED CLOSED. R01 PASS_SCOPED; R02 PASS_SCOPED; R03 PASS_SCOPED; R04 H-T/H-E FAIL_SCOPED; R05 PASS_SCOPED; R06 PASS_SCOPED; R07 ACCEPTED_SCOPED. Overall ACCEPTED_SCOPED_WITH_DISCLOSED_LIMITATIONS. 18/18 raw panels, 18432 raw records, 27648/27648 stored parity comparisons, zero numeric/rank disagreements; 39/39 historical input hashes, 7/7 source dependencies, 6/6 MI01 bindings, 6/6 LC01 seals. G0 inherited and independently reviewed in scope, not claimed newly repeated. MI operator tables [0001,0110,1101,1011]; LC [1001,1011,1101,0001]; common 576 keys/model MI0->LC3, MI2->LC2, MI3->LC1; no LC XOR reference. LC positive 4608/4608, routes 384/384. Threshold 244/256 TRAIN and 487/512 TEST per model. All 24 model x intervention x split criteria fail.

| Frozen model | T TRAIN/256 | T TEST/512 | E TRAIN/256 | E TEST/512 |
|---|---:|---:|---:|---:|
| A113 | 176 | 341 | 176 | 340 |
| A227 | 124 | 231 | 116 | 224 |
| A349 | 132 | 296 | 132 | 292 |
| B113 | 131 | 269 | 144 | 288 |
| B227 | 138 | 278 | 128 | 256 |
| B349 | 154 | 306 | 144 | 288 |

Actual historical N/N1/N2 each 9216; T/E/P each 4608; 41472 logical evaluations; 184320 recurrent transitions; historical inputs 18004655 bytes; raw panels 11717188 bytes before result receipt; elapsed 41.36 s; sampled RSS 85581824 bytes; sampled threads 3, 840 samples; zero optimizer/backward/new parameter sets/retry. Limits: 180s, RSS 2 GiB, threads 4, inputs 32 MiB, evidence 16 MiB. Historical ordinal replay from original ledgers was not fully independently repeated; N parity is scoped to stored native/reference evidence. Derived batch accounting from frozen source: N/N1/N2 each 144; T/E/P each 72; 648 head/cell batches and 2880 recurrence batches, not direct runtime counters. conhost possible descendant observed; role unresolved; practical trusted execution, not adversarial isolation. No scientific discrepancy detected requiring rerun. All disclosed limitations accepted by Owner.

## Scientific knowledge
DL01-D1-K01 PASS_SCOPED: frozen native cell/downstream decomposition with same native representation preserves recorded bit logits; N/N1/N2 parity in tested Local rows.
DL01-D1-K02 FAIL_SCOPED: H-T canonical Boolean and one-hot replacement through frozen routed cell insufficient for threshold on all six models/both historical splits.
DL01-D1-K03 FAIL_SCOPED: H-E direct exact effective operands with canonical context through frozen downstream insufficient on all six models/both splits.
DL01-D1-K04 PASS_SCOPED: LC01 positive reference exact on own historical typed semantic and routing contract; confirms diagnostic positive-reference validity, does not add a new LC01 training finding or establish MI01 equivalence.
DL01-D1-K05 UNRESOLVED: D1 narrows the question to native representation compatibility versus computational insufficiency; canonical substitution failure does not eliminate native context-dependent computation, determine unique cause, or select a new architecture. Refines DL01-D0-K06 without duplicating its broader localization claim.

F5 OPEN. D1 closed accepted negative findings scoped. G2 locked design [exact commit a318759cd6caf1ce0b0dd0aed5d8bdd6aa9b043c](https://github.com/minhtri22/icc/blob/a318759cd6caf1ce0b0dd0aed5d8bdd6aa9b043c/docs/ICC_F5_DL01_G2_PROGRESSIVE_NATIVE_INTERVENTION_DESIGN_V01_VI.md), blob dd49aaf18018259c58ab693d4a6e29e90384f408, 192 strata and 3936 reserved evaluations, ceiling 4096; no execution grant. D2–D4, TRAIN/TEST, architecture change, F6/F7 remain locked/unopened. No new scientific evidence generated by this settlement. No infrastructure knowledge entered in lineage.

Scientific Knowledge First — Capability Before Efficiency.
Reuse First — Adapt Second — Build Only What Is Missing.
