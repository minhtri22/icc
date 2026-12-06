"""Verifier role. Consume sealed predictions using the independent V04 scorer."""

from cc03 import evidence, verifier


def verify_checkpoint(output, seals, keys, bindings, principal, byte_limit,
                      ledger_root, sequence, active_ns, ledger_limit):
    """Return exact panel ledgers and all joined contrast outcomes, if valid."""
    if principal in {binding["evaluator"] for binding in bindings.values()}:
        raise PermissionError("verifier must be distinct from evaluator")
    ledgers, scores = {}, {}
    for partition in ("TRAIN", "TEST"):
        ledgers[partition], scores[partition] = verifier.verify_prediction(
            output / partition.lower(), seals[partition], byte_limit,
            keys[partition], bindings[partition], principal)
    splits = {key: set(rows) for key, rows in keys.items()}
    if splits["TRAIN"] & splits["TEST"]:
        raise ValueError("independent verifier key panels overlap")
    pairs = None
    if all(rows is not None for rows in scores.values()):
        pairs = verifier.score_contrasts(scores["TRAIN"] | scores["TEST"], splits["TEST"])
    contrast = evidence.canonical({
        "schema": "icc-cc03/pr06-contrast-ledger/1",
        "panel_ledgers": {partition: evidence.sha(raw) for partition, raw in ledgers.items()},
        "pairs": pairs,
    })
    members = {"train.json": ledgers["TRAIN"], "test.json": ledgers["TEST"],
               "contrasts.json": contrast}
    binding = evidence.sha(evidence.canonical(
        {partition: evidence.sha(raw) for partition, raw in seals.items()}))
    seal = evidence.seal_bytes(members, "verifier", principal, sequence, active_ns, binding)
    evidence.publish(ledger_root, members, seal, ledger_limit)
    return ledgers, contrast, seal
