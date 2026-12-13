# ICC F5 DL01 D4 — Actual TEST scientific receipt V01

2026-12-13 ICT. Parent CP82. D4 V01 complete and author-QA verified. H-L `FAIL_SCOPED`. H-J `FAIL_SCOPED`. The decision covers prospective bounded exploration on the fixed historical MI01 Local domain for the B1155 model, three paired seeds and the specified training budget.

## Owner authorization and Native Core terminal

Owner approved `ICC_F5_DL01_D4_POST_ACQUISITION_OWNER_TEST_DISPOSITION` for exactly one frozen TEST invocation. The full binding was recorded in Native Core at lease epoch 83 before dispatch. The earlier acquisition grant was consumed at terminal 6540. [Owner disposition](chatgpt-conversation://6b1debdb-2ae4-83ec-bce7-4e2db4e862cc) · [acquisition admission](https://github.com/minhtri22/icc/commit/feacc3da570acff9d1a09182a2943aa8fbdd848d) · [acquisition receipt](https://github.com/minhtri22/icc/commit/abfe62c0d318d582585e296664b8c646fb5983d8) · [locked design](https://github.com/minhtri22/icc/commit/bf2f243a39bb2e96fe6f1297e67493a5dad60489) · [implementation](https://github.com/minhtri22/icc/commit/4da1c7d23da493450b29909dd7610a10385afd1b)

| Field | Verified value |
|---|---|
| Machine‑1, task, generation | `dev_dd73ebfa742f468f2d212bade88c175b`, `tsk_8b4e3f8327f55faded5adb2b`, 1 |
| Ordinary Native Core | `task_job_submit`, `cwd=.`, operation `icc-d4-test-cp82-one-shot-v01` |
| Proxy and node job | `rjob_f2aecd104735a32d2665aabda89b4445`, `job_be8724eedc501fd7e39d8da2f9cdec3b` |
| Terminal | 6709 `SUCCEEDED`, exit 0, stdout EOF, empty stderr EOF |
| Exact argv SHA-256 | `1666d080c7b2f42651b95c686c29baec0d95b235ec1762db8e3b7dd4aa1eec3f` |
| Design SHA-256 | `685da1c4d70f737433a128d4dcdd695ba83a0d183cbac0aa2ecfc5542215000f` |
| Source SHA-256 | `802b435a996dc3843a37a1c6a33528af018366a36135ea3eadc2af761808de72` |
| Manifest SHA-256 | `7eb157b7b961a3b14a156a2e284b5cb943b7f45956e3866c207722f43cdd3367` |
| Pinned acquisition.json SHA-256 | `542c64b6fa21dfcc7b3e4dec7060934c3e7884af1631a377ddb06e8255316d0a` |
| Terminal result.json SHA-256 | `d3946e89d4f7a5a6699ad13d7b0aa6e6d0611e4b479dafea15dc665d1ec08096` |

## Complete-data self-QA

The author recalculated all 6,144 TEST rows from the sealed teacher/free logits and all 9,216 historical TRAIN rows from their 18 acquisition panels. Read every panel to EOF and checked contiguous batches, deposited SHA-256, row order, semantic oracle and TEST partition, emitted tokens, unique argmax, both serialization orders, strict and binary correctness, per-operator metrics, complete group keys, teacher cross-entropy and all three unique unordered TEST witness classes. The three denominators matched the pinned roster before dispatch. The post-run QA independently derived the pairs by comparing semantic keys and matched the outcome counts. The six update-608 binary seals matched before and after TEST, and the evaluator checked that checkpoint bytes survived restore and evaluation unchanged. The author read the exact terminal result hash through Native Core and independently hashed the full result and all panels on Machine‑1.

Every run has 1,024 TEST rows, 256 per operator and 128 full groups, 32 per operator. Each group has eight rows covering all four effective operand assignments in both serializations. Strict success requires the correct bit followed by EOS, both from unique argmax over all three logits. Witness success requires strict correctness at both ends. Operator columns are Q0 AND, Q1 XOR, Q2 implication and Q3 reverse implication in that order.

| Run | Final TRAIN strict /512 | TEST strict /1,024 | TEST strict per operator /256 | TEST full groups /128 | TEST full groups per operator /32 | Operand flip /640 | Operator change /960 | Role change /320 |
|---|---:|---:|---|---:|---|---:|---:|---:|
| L-113 | 352 | 706 | 192 / 130 / 192 / 192 | 0 | 0 / 0 / 0 / 0 | 4 | 500 | 10 |
| M-113 | 366 | 734 | 207 / 143 / 192 / 192 | 3 | 3 / 0 / 0 / 0 | 87 | 420 | 14 |
| L-227 | 352 | 706 | 192 / 130 / 192 / 192 | 0 | 0 / 0 / 0 / 0 | 25 | 427 | 21 |
| M-227 | 366 | 722 | 209 / 129 / 192 / 192 | 3 | 3 / 0 / 0 / 0 | 56 | 403 | 16 |
| L-349 | 352 | 704 | 192 / 128 / 192 / 192 | 0 | 0 / 0 / 0 / 0 | 0 | 512 | 0 |
| M-349 | 363 | 704 | 189 / 131 / 192 / 192 | 0 | 0 / 0 / 0 / 0 | 44 | 405 | 10 |

For each run, the required strict floors are TRAIN 487/512, TEST 973/1,024, and per operator TRAIN 122/128 and TEST 244/256. The required fully correct group floors per operator are TRAIN 16/16 and TEST 31/32. Witness floors are 608/640, 912/960 and 304/320, respectively. Every seed and regime failed both Local splits and all three individual TEST witness floors. Acquisition was `NOT_ESTABLISHED` for each run.

| Run | TEST binary /1,024 | Binary full groups per operator /32 | Teacher CE | Initial EOS | Termination failures | Tied rows |
|---|---:|---|---:|---:|---:|---:|
| L-113 | 706 | 0 / 0 / 0 / 0 | 0.304834235 | 0 | 0 | 0 |
| M-113 | 734 | 3 / 0 / 0 / 0 | 0.287245909 | 0 | 0 | 0 |
| L-227 | 706 | 0 / 0 / 0 / 0 | 0.304138968 | 0 | 0 | 0 |
| M-227 | 722 | 3 / 0 / 0 / 0 | 0.310938081 | 0 | 0 | 0 |
| L-349 | 704 | 0 / 0 / 0 / 0 | 0.304653442 | 0 | 0 | 0 |
| M-349 | 706 | 0 / 0 / 0 / 0 | 0.306312364 | 0 | 2 | 0 |

## Scientific adjudication

The complete-data contract checks protocol validity first and completeness second. Terminal, evidence, denominators, acquisition binding and execution budgets verified before scientific adjudication.

- **H-L `FAIL_SCOPED`.** All three Local-only seeds failed final Local competence and did not establish acquisition under the locked contract. Strict TEST was 2,116/3,072 overall and 0/384 strict full groups.
- **H-J `FAIL_SCOPED`.** Required Local-only competence and acquisition failed. Paired L−M strict full-group gains were −3/128, −3/128 and 0/128 for seeds 113, 227 and 349, below the ≥7/128 requirement in every pair. Joint strict TEST was 2,160/3,072 overall, with 6/384 complete strict groups, all Q0. Joint's failure is scoped to Local competence.

The result supports no Local-only rescue at this budget. Scope is limited to this model, these three paired seeds, the historical Local roster and the fixed allocation. The Joint treatment bundles added tasks, batch size and target normalization. The experiment leaves the mechanism of the shortfall unresolved.

## Actual TEST resource use and custody

TEST consumed 6,144 rows, 258,053 of 270,336 recurrent transitions and 24,581 of 36,864 logical head rows. Parent wall time was 3.953 s against 180 s with 15 s reserved for terminalization. Combined acquisition and TEST evidence occupied 6,438,888 bytes against 32 MiB. TEST optimizer updates, new parameters, retrains, architecture changes and retries were all zero. Research Adapter use was zero.

| Worker | Samples | Peak sampled RSS in bytes | Peak sampled threads |
|---|---:|---:|---:|
| evaluate | 199 | 35344384 | 4 |
| final | 7 | 46706688 | 4 |
| release | 1 | 46288896 | 4 |

OpenBLAS used one thread. Resource observations cover sampled workers under the trusted execution contract. Machine‑1 stores the raw files under `diagnostics/ICC_F5_DL01_D4_V01`.

| Frozen model at update 608 | Weights SHA-256 | TEST prediction panel SHA-256 |
|---|---|---|
| L-113 | `1c1583a47a0c2e83e16adeb9cb1ca4208cc139964eb6eb4c0d71f03509fb14ef` | `96cc25a6ef523791521559517743207728439c3c660d3db25ffd5fda423e3c02` |
| M-113 | `23396f0cc9cc856f4f7e2223f795951015cbbd01b2bce4e9e9f8208f35b22130` | `d98d9119d8a829c93a3ae8cd056143521bfd1d1be6fc8137dbc3347e013305ed` |
| L-227 | `448029c9a77c3fe81cd190a584ed6c33f28366c5da69e3c8f0d13bcd770a6e26` | `205388b3e5d0fc10db7ccf3d37f10fc57c8b729263bd33de5aef41247117e32f` |
| M-227 | `654e3af57bdf5c8d88b2393e50f13c2b5f80692edd131cac3ea8b17c57d8c6ae` | `83797388e17ec2472215be4cc45f950a0a4a6095b6d6d29b8ce4b426d047fab3` |
| L-349 | `d3835c59c0b1de75671057807e4d3acd8fca19b9c973328995054386539f1d70` | `dfa41dcf1555fd7f5bef3779414a03533262e5e417b5f94d847ae067b418ccca` |
| M-349 | `58e65a7604eb810174414890baf194e1ed9f3030fdcf168695cffe47c68fcd43` | `30a031f1f3419130e9a7cf197ebd86fdfe9febae65af239c362f8c083f45ee80` |

| Other TEST evidence | SHA-256 |
|---|---|
| `test_release.json` | `9011d4d125ee8c3686cbddcb5d059d7554b7fb91921ab0c53015e08ff83adb6d` |
| `local.test.json` | `db90a8bd2c712026ed9d999537e8948ecfcfc294dff569ae39fa82908c27aa7d` |
| `test_evaluation.json` | `1ddda34bf48256a695731f9a6dc8e303780590407c303a6b2d776994415413bd` |
| `result.json` | `d3946e89d4f7a5a6699ad13d7b0aa6e6d0611e4b479dafea15dc665d1ec08096` |
