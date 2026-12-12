# ICC F5 DL01 D4 — Actual acquisition receipt V01

Date 2026-12-12 ICT. Parent CP80; one-shot grant consumed CP81. Author acquisition evidence verification complete; TEST locked, final H-L/H-J not adjudicated. No repeat execution.

## Exact authority and terminal
Owner approved design bf2f243a39bb2e96fe6f1297e67493a5dad60489, implementation 4da1c7d23da493450b29909dd7610a10385afd1b, admission feacc3da570acff9d1a09182a2943aa8fbdd848d. Source SHA256 802b435a996dc3843a37a1c6a33528af018366a36135ea3eadc2af761808de72; manifest SHA256 7eb157b7b961a3b14a156a2e284b5cb943b7f45956e3866c207722f43cdd3367; design SHA256 685da1c4d70f737433a128d4dcdd695ba83a0d183cbac0aa2ecfc5542215000f. Predispatch exact readback 3/3, allocation absent.
Ordinary Native Core operation icc-d4-acquisition-v01-once, proxy rjob_1e8c05f41664c5ae92d08c803515a90d, node job_c835ef70f603a402c5eefa29235ae4cc, argv SHA256 1df3d93bd952896c1a6a1325149f6b93280df81f49aa6a413c3cf54ecad821c8; terminal6540 SUCCEEDED exit0, stdout result, stderr empty EOF. Machine-1 ICC task tsk_8b4e3f8327f55faded5adb2b, generation1.
Raw diagnostics/ICC_F5_DL01_D4_V01/acquisition.json, 93404 bytes, SHA256 542c64b6fa21dfcc7b3e4dec7060934c3e7884af1631a377ddb06e8255316d0a. Custody SHA256 893cf5b4544e1f2bbb2ffa31da45f0aab4a92d87bf64c9dbaaac544363ba303c. L TRAIN hash e6bf3d2608a7fa28e0baf9b1fdaac62baf522220a06a6d5e4f04d497850ef20b, M TRAIN hash 5543cd2094fb7ef0d2a13923cd8548c30647d8b6d8a092e8f96d65fbc668801a. Six run receipt hashes verified to EOF, no TEST artifacts. No Research Adapter, retry, architecture change or new model calls after terminal.

## Resource accounting
{"eval_rows":9216,"head_rows":401192,"presentations":129024,"targets":362496,"transitions":3718952,"updates":3648}
Wall 80.57799999997951 s; output 4783791 bytes; peak sampled worker RSS 47329280 bytes; threads4; 3957 observations (6x658 learner, custody2, audit7), NO_CANDIDATE all samples, OpenBLAS1 in six receipts. Unique historical inputs 2120202 bytes, read in custody and audit. Per-worker sampled scope, not hard isolation or process-tree guarantee. Training recurrence3330048, evaluation recurrence388904; training heads362496, evaluation heads38696. TEST 6144 reserved rows not executed.

## Read-only Author verification
All 18 prediction journals read to EOF in contiguous ranges, 9216 rows; 18/18 weight hashes checked via Native whole-file SHA readback, not independent full binary hashing. Reconstructed semantic oracle from sealed Local TRAIN payload; recalculated per-operator strict and binary counts, full truth-table counts and teacher CE from saved logits; all matched scores (CE tolerance 1e-12). Three paired initial weight and prediction hashes identical. All six update journals read to EOF, 3648 rows, 24 epochs per regime, exact per-epoch Local coverage, batch sizes, identity/order and nonlocal counts; 1824/1824 paired Local IDs and recorded digests identical. On-device independent scorer and journal accounting completed. Author readback is not distinct independent reviewer acceptance; no full independent rehash of weights, replay of optimizer trajectories or independent per-row replay of nonlocal IDs (journal records counts/digests). Retention recalculated from saved group keys.

## Actual Local TRAIN scores (strict /512, groups /64)
|Run|0|304|608|Groups 0/304/608|Retained|Final Local TRAIN|
|---|---:|---:|---:|---|---:|---|
|L-113|47|288|352|0/0/0|0|FAIL_SCOPED|
|M-113|47|358|366|0/1/1|0|FAIL_SCOPED|
|L-227|5|288|352|0/0/0|0|FAIL_SCOPED|
|M-227|5|307|366|0/0/2|0|FAIL_SCOPED|
|L-349|110|324|352|0/2/0|0|FAIL_SCOPED|
|M-349|110|351|363|0/0/0|0|FAIL_SCOPED|
All six fail necessary final TRAIN criteria. L final strict and binary 1056/1536=68.75%, operator-only reference68.75%; M1095/1536=71.2890625%, M-L gains14,14,11. Local-only per operator96,64,96,96 per128. Q0/Q2/Q3 final L first-bit rankings exactly fixed operator reference all three; XOR L113/L349 all0, L227 varies (40/128 match fixed zero reference;64/128 correct). Do not infer all predictions are constant or a unique internal shortcut. M113 final per operator103,71,96,96; M227105,69,96,96; M34994,77,96,96. Final binary-to-strict discrepancies zero, initial EOS zero. Groups0->3->3 pooled over384, all observed full groups AND; none of three mid successes persist. Local final0/192; Joint3/192. Initial->final Local teacher CE L1131.100573->.304745; L2271.175445->.304456; L3491.095502->.304690; M1131.100573->.286440; M2271.175445->.294276; M3491.095502->.293323. No Local-only rescue at this budget; not architecture impossibility or specific gradient mechanism. M treatment bundles extra tasks, batch size and target normalization. H-L/H-J positive conditions impossible given necessary TRAIN failure; final complete-data adjudication remains pending TEST; no inferred TEST outcome.

## Exact 18 snapshot seals
|Run|Update|Weights SHA256|Prediction SHA256|
|---|---:|---|---|
|L-113|0|661dc2f42499e98bdf899ee66770d3e5add7a08c8e11099a787ecfb26eb878da|92263af776e0f7b37d39af2949bdd2b681b59178371cc4b3a0f9aa9eef61ac0a|
|L-113|304|1bca2c5694247b5858d4c05a3679ee5805e7c88190ea89d4d79985cd7eba44ab|6482b25b84cffb6d3fedb7473d35069135710dae4797db02c39bf4d84625980e|
|L-113|608|1c1583a47a0c2e83e16adeb9cb1ca4208cc139964eb6eb4c0d71f03509fb14ef|91f37ea8ae36e8fa752e902bc1f01d31abd2c1767017f1d52ee791a0b3715865|
|L-227|0|4b6ba972730fb76cdab9b890b2dff3c5c6402a01cd33ab72ca69c971bf8ddfc7|201d3d0de6d42642610608f1ada6cf64fdb3d45607f0ec3c447157961447c4ee|
|L-227|304|fce244ae6b473235dfd1e489afd6045af5569dc71e12aad2f42a39f5192aa2c8|e1ac6ec44b47de336ae3b8ca8d7f24378a1a053f59246fbecf38fa4025bb371f|
|L-227|608|448029c9a77c3fe81cd190a584ed6c33f28366c5da69e3c8f0d13bcd770a6e26|df87224b7e29e3cd5794c8d6bee446831fe2065b60f7a71bfb425566f9048704|
|L-349|0|9b8ee8d992ae38fe349900e97b7c4ea4261c0d8b923c3499884d64d17f6c0de2|251f67d6e137dab122c3ba382cb54bdc1a2e670c9b65879cb66c0c04a205c157|
|L-349|304|c37e3cc18c365a15f373a8871d76bf2a5cf4788825e1ca2bb619197672bd1ebb|304fa062ae8f20899d9f379d1a5b86ee6b1129822c18d8c80f93b3e5f8bce92c|
|L-349|608|d3835c59c0b1de75671057807e4d3acd8fca19b9c973328995054386539f1d70|b27d202dfdaadc700fd8418f72bb8534fbd756fb37529076637d3d2a82343b4a|
|M-113|0|661dc2f42499e98bdf899ee66770d3e5add7a08c8e11099a787ecfb26eb878da|92263af776e0f7b37d39af2949bdd2b681b59178371cc4b3a0f9aa9eef61ac0a|
|M-113|304|03e4cf1ace6f5036790282dd7b7f25c943a65b7eb9531046dd150f70e42dc19c|9717569a1edaec2890316fd09fb920926a07f6d6ad2d431a887c18b8512a6a1b|
|M-113|608|23396f0cc9cc856f4f7e2223f795951015cbbd01b2bce4e9e9f8208f35b22130|a9d61349ebe6dddc5c84043492de0d2a45256bff7c2affaaf1279aac2f26a5b3|
|M-227|0|4b6ba972730fb76cdab9b890b2dff3c5c6402a01cd33ab72ca69c971bf8ddfc7|201d3d0de6d42642610608f1ada6cf64fdb3d45607f0ec3c447157961447c4ee|
|M-227|304|af6c58098eb95b5abd150ff170e8c6e10c772639325df85815830f0111e95619|6e48c2f75b04b0f9c95a3354832aa98c6ef8f3effeb6efee7535524f8b6c42db|
|M-227|608|654e3af57bdf5c8d88b2393e50f13c2b5f80692edd131cac3ea8b17c57d8c6ae|51ae1bcaa96627650799dab513673d2705fbed7bbdcb9ec5f3eec7a3cd8ca689|
|M-349|0|9b8ee8d992ae38fe349900e97b7c4ea4261c0d8b923c3499884d64d17f6c0de2|251f67d6e137dab122c3ba382cb54bdc1a2e670c9b65879cb66c0c04a205c157|
|M-349|304|710cb78e75abedd265847467630f6bee5feceb659bdc6c352ae2a1004633d53b|75a46423ba523dc01c3d4324e631ae278b908d7e27aa52b5493af51968fe46bb|
|M-349|608|58e65a7604eb810174414890baf194e1ed9f3030fdcf168695cffe47c68fcd43|74c408a86d998d23b77e0bc7d34b4461194133cb726dd1e22057fa30514944d6|

## Journal evidence hashes and lengths
{
  "L-113": [
    "82d49e8314cdef266057ad1104f36df44094b7c2df185b590cec98809cebf610",
    271109
  ],
  "M-113": [
    "c7236c989bde0f1a85be1b444153cd723b04a5e05c876e0872f7fd37e377ee48",
    273542
  ],
  "L-227": [
    "687dc27bcc8ae4b638948f71ecef864b19a433b70f19e197a7df0f2ca02164e2",
    271182
  ],
  "M-227": [
    "bb9c206b68f57da1784a8c73eece8f6424b3740b620c6eabe7454bd13a1e6fc2",
    273626
  ],
  "L-349": [
    "6a06d46a754857789fb1fb8d7501e03e7080a85e6f3c96a77b6af7f730d9d31e",
    270962
  ],
  "M-349": [
    "527ec8f19eac0e057b6dd71f87bc7c712142516c849a572f3a1b2611cdbcfd17",
    273477
  ]
}

## Final disposition
ACQUISITION_COMPLETE_SCOPED — ALL SIX FINAL LOCAL TRAIN CONTRACTS FAIL_SCOPED — TEST NOT_RUN — H-L/H-J FINAL ADJUDICATION PENDING. Six final seals available. Next Owner adjudication on value of exact reserved TEST and separate authorization, or scoped closure with incomplete evidence. No automatic TEST, updates, qualification, rerun or architecture change. Canonical main fc69e969f52a258a2d196c2ae0f4e55d4d7001f8, 58 lineage entries preserved, F5 OPEN.

Scientific Knowledge First — Scientific Knowledge Inheritance — Capability Before Efficiency.
Reuse First — Adapt Second — Build Only What Is Missing.
