# ICC F5 NSI01 — Scientific V01 terminal adjudication
Operation ICC_F5_NSI01_SCIENTIFIC_V01_TERMINAL_ADJUDICATION; parent CP125. Exact scientific package 6436ad2564a61f9d5d74c0a8eea037fe98090bb2. Author self-QA. Owner one-shot consumed; no retry.
## Observed terminal and custody
Operator HOLD_TECHNICAL, exit1, process_terminal=true, streams_complete=true, timed_out=false, elapsed0.5121289s. First sampled resource check PASS: RSS35049472 bytes, threads4, children=[], no failed predicates. Runtime/console issue did not recur in this attempt.
| artifact | SHA256 |
|---|---|
| operator-terminal.json | 2064528d73349ac99d1ef53c2543a325acb3040492c567d9028ba5a399586843 |
| one-shot.lock | 3b7183ef684687358fbfef5ed6795f1ac044ca3f5618f5444d2901b0a4a2ed0a |
| stdout.log | f8b782af7b9bcb424167c564cf9e235cec1ec5bea2f8885845d8f9d33f7e73d4 |
| stderr.log | 34069aaabdb339e1d0b0f0f9c71cc339d9b75cd7714ba3ea17e755516de14eb0 |
| journal.jsonl (0 bytes) | e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855 |
| custody-train/seal.json | 58207d1dd1a490f1fb2b52e7749b66dc45d7555504616180b486f918df4d8aba |
| custody-test/seal.json | 7308f9c0bf8e6c9b6f2ee876b33d09d87c33a327878da821ce55ab2ce404a0b3 |
| train-release/seal.json | a1b4464b18aa7321a5cc327df50583bab985626a03ec76a0b0a9c9016130e01f |
Ordinary Native Core readback: five root terminal files and three seal directories. 12/12 sealed member SHA256, sizes, EOF and exact directory inventory agree with seals (Native Core reported raw file hashes, not independent binary rehash). Scientific roster materialized under grant: 384 TRAIN and 768 TEST rows, 7680/15360 token bytes, 384/768 label bytes; both custodian seals and TRAIN release sealed/readback. TRAIN_RELEASED journal event not written; learner never invoked. TEST private custody exists, no TEST release artifact; no test evaluation. No acquisition snapshots or terminals; no model initialization/forward/update. All scientific model-work budget unspent; one-shot consumed, not reusable. No roster content disclosed or used for tuning.
## Deterministic defect
Exact flow SHA256 15a828055f3c1aeaa308938ac328466e7fa4381b7af63468d0f94f895414c954. Line289 assigns j=Journal(s). Scientific roster validation line302 binds q,i,j,x,v in a normal for loop; j becomes the right-role integer in the same execute scope. At line347 j.add("TRAIN_RELEASED",seal=tr["seal"]) raises AttributeError("'int' object has no attribute 'add'"). This is a source-level variable-shadowing bug introduced in scientific-only independent validation, not infrastructure or model behavior. Prior AST/pin QA missed it; fixture V02 did not exercise that scientific-only code. No H-A/H-S/H-I verdict.
## Minimal correction proposal
In a new separately pinned successor only, rename right-role loop variable in lines302,303,307 to rhs (or equivalent); retain exact formula, tokens, roles, roster, all learning code and budget. No architecture changes, no synthetic rerun. Use static scope/dataflow check for journal binding and compare unchanged scientific expressions under alpha-renaming; preserve original V01 directory and grant. Reuse deterministic roster under approved successor contract without new draw, keep TEST sealed until closure, separate new output root and new exact grant. Do not run corrected candidate on V01 admission; Owner must explicitly authorize new one-shot. No extra reviewer or infra branch. Scientific lineage 75 IDs unchanged; no scientific finding. Next ICC_F5_NSI01_SCIENTIFIC_V01_JOURNAL_BINDING_MINIMAL_CORRECTION_AND_SUCCESSOR_ADMISSION.
