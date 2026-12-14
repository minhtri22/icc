# ICC F5 NSI01 — Causal sufficiency V01: scientific settlement
Operation ICC_F5_NSI01_CAUSAL_EXACT_ONE_SHOT_EXECUTION_AND_SCIENTIFIC_SETTLEMENT. Parent CP148. Design eba6fecdc88579004391f0268d01b612dcbba50a, exact candidate 11ddde6697aff151bd6e582f8e61887fed76470d. Owner explicitly approved, separate exact grant consumed; no retry. Author self-QA. COMPLETE_SCOPED scientific assay on historical held-out TEST, not fresh generalization confirmation.

## 1. Terminal and raw evidence QA
Owner-console operator terminal SHA256 368836042b77a08e87b152af6c6c1deb3816af973ba30b6df6a48b64d8069530; manifest 5a61e383a36499845b0c8d6729f9ea4e77d2ed8712f9ced04fc4aca27fc033f4; grant fd3c37e71845233ae80248e41691a1882929c35938bd9deefdbda74b10b88fa1; lock ce1ab6020e52e648f6cef3131035897d8940360dbc6db40dc957b1860a6defc7; stdout 4f7319f5729dd040375ab339347e09cb63183564f302414b74c0f74eddc2a29c; stderr empty; worker terminal seal 66318bf16477d4b6aee140c234caecf4c483e5236a7ee90de15b8eab3f828621; outcome seal e3ac7fc848637bf312a192fe5976f234f5a24ed9e82e10ead11c4f922fb7551a; outcome.json cb8d721d84fcd989f8dbb5ed8ec0cf4d914431d98e2425f760a94122b3a0a19d; journal 445f316e48f9d0127d8e2c29993fef91c228d6b5ac3830047999b6e9c8491781.
Read-only Ordinary Native Core audit rjob_259e5a516b467ad3e9f7056a0a17fc32, node job_93af2e4e74430a0486856e36379d159d, terminal7016 SUCCEEDED exit0 stdout EOF stderr empty. Python stdlib independent logic: verified exact source hashes, terminal/lock/grant/stdout/stderr/journal, 24 sealed sets/66 members (sizes/digests, inventory, roles, binding), all13 journal events and six reservation/completion pairs, exact input/output seal links, inherited keys/labels and typed lookup. Reconstructed all4608 hybrid inputs byte-for-byte from stored native/reference rows; re-scored all9216 condition rows, 1152 groups, 46080 witness joins; metrics, row/group patterns, conditional effects and margin interactions match sealed verifier exactly. No model/readout recomputation or import; verification establishes provenance and scoring, not independent replay of numeric logits. Prior raw core equality3/3 and synthetic parity0 retained. Wall1.1625154s, peak RSS35643392B, 4 sampled threads,17 samples, artifacts337687B, no timeout, complete streams, exit0. Six batches/4608 new readout rows consumed, zero full model calls/updates/new roster, C00/C11 inherited. Grant remains historical consumed record; no new execution permitted.

## 2. Locked primary verdict
|Seed|C00 correct|C10 operand|C01 operator|C11 typed|C00 groups|C10 groups|C01 groups|C11 groups|
|---|---:|---:|---:|---:|---:|---:|---:|---:|
|113|503|614|554|768|3|34|1|96|
|227|485|594|553|768|0|46|0|96|
|349|524|638|529|768|4|39|4|96|
|Total|1512|1846|1636|2304|7|119|5|288|
Row denominators768/seed; groups96/seed. H-O FAIL_SCOPED, H-Q FAIL_SCOPED: no seed achieves exact restoration under either single substitution. C11 exact all seeds, 2304/2304 and 288/288 groups (1152 unique reference contexts repeated for two serializations). Joint reference substitution sufficient on fixed frozen boundary. Cannot infer that all contexts require both, nor exclusive cause. Locked partial rule C10 supported: strictly exceeds C01 in correct rows AND exact groups for every seed. C10 80.12% vs C01 71.01%, native65.625%; C10 groups41.32% vs C01 1.74%, native2.43%. C10 advantage is partial, not H-O PASS; does not prove dominant cause of acquisition failure.

## 3. Paired rescue and damage
|Seed|C10 rescue|C10 damage|C10 net|C01 rescue|C01 damage|C01 net|
|---|---:|---:|---:|---:|---:|---:|
|113|198|87|111|100|49|51|
|227|200|91|109|92|24|68|
|349|184|70|114|87|82|5|
|Total|582|248|334|279|155|124|
792 native wrong rows,1512 native correct. C10 recovers582/792 but breaks248/1512; C01 recovers279/792 but breaks155/1512. Group rescue/damage C10 113/1, C01 2/4. Thus isolated canonical substitution does not monotonically preserve learned function; residual native components can be incompatible with restored counterpart. Evidence does not determine original learning dynamics.

Pattern order C00,C10,C01,C11: rows 0001=109,0011=101,0101=404,0111=178,1001=33,1011=215,1101=122,1111=1142. Among792 native failures, both restorations required among these four conditions on109, operand-only sufficient but operator-only not on404, converse101, either single sufficient178. Groups 0001=168,0101=111,0111=2,1001=1,1101=3,1111=3; no0011 or1011. 168/281 native-inexact groups need both under tested substitutions; do not infer universal necessity beyond these endpoints.

## 4. Interaction and functional localization
Row correctness contrast I=C11-C10-C01+C00 mean per seed .134115/.138021/.162760, pooled334/2304=.144965; sign counts positive479 negative178 zero1647. Group interaction per seed .666667/.520833/.593750, pooled171/288=.593750; positive172 negative2 zero114 (signed sum includes I=2 cases). Margin interaction means3.705319/4.439313/3.781052, positive1659 negative642 zero3 overall. Positive aggregate nonadditivity in fixed metrics, not proof of biological/mechanistic synergy or uniform interaction.
Conditional row effect of O at native q +334/2304, at typed q +668/2304; Q at native operands +124/2304, at typed operands +458/2304. Each restoration more beneficial when the counterpart is typed in aggregate. No p-values or independence assumption.
Oracle-changing both-correct witnesses (pooled):
|family|denominator|C00|C10|C01|C11|
|---|---:|---:|---:|---:|---:|
|selected|1152|247|908|157|1152|
|operator|1152|517|420|640|1152|
|swap|384|108|96|31|384|
|one_role|576|99|463|48|576|
Operand restoration preferentially improves selected-bit and one-role response, but operator/swap witnesses can worsen. Operator restoration improves operator-only response but not ordered role response. Per-operator correct counts C00(560,458,494), C10(758,494,594), C01(572,513,551), C11(768,768,768) for Q0/Q2/Q3. These are existing paired diagnostics, not new hypotheses/independent samples.

## 5. Scientific disposition
NSI01-K16 FAIL_SCOPED H-O; K17 FAIL_SCOPED H-Q. K18 PASS_SCOPED joint substitution restores exact fixed corpus while neither single does; 109/792 failed rows and168/281 failed groups exhibit 0001 pattern. K19 PASS_SCOPED consistent partial advantage C10 on both metrics each seed. K20 PASS_SCOPED positive aggregate factorial interaction per seed for row/group correctness and margin; not uniform. K21 PASS_SCOPED isolated canonical restoration causes both rescue and damage, 582/248 vs279/155. K22 UNRESOLVED upstream formation mechanism and existence of transferable noncanonical joint code; K15 relative sufficiency now scoped adjudicated by K16-K21, historical entry not edited. No causal claim about original training, no architecture change. One-shot consumed and locked.
Next proposed single scientific question: ICC_F5_NSI01_COUPLED_SEMANTIC_FORMATION_CAUSAL_ORIGIN_MINIMAL_DESIGN. Determine whether failed operand formation originates in native value fields, ordered role selection, or their coupling with operator formation, using inherited evidence and minimal prospective design only; prioritize ordered functional competence rather than canonical field accuracy. The present assay localizes a readout-boundary problem, not upstream cause; no new execution authorized. F5 OPEN.
