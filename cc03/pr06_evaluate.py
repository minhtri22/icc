"""Evaluator role. The supervisor provides only released features and sealed weights."""

from struct import pack, unpack

from cc03 import evidence, forward


def evaluate_checkpoint(checkpoint, panels, bindings, output, sequence, elapsed_ns, byte_limit):
    """Publish both predictions; no correctness calculation or optimizer state."""
    if panels.keys() != {"TRAIN", "TEST"} or bindings.keys() != panels.keys():
        raise ValueError("both authorized panels are required")
    first = bindings["TRAIN"]
    if any(first[k] != bindings["TEST"][k] for k in first.keys() - {"partition", "input_role"}):
        raise ValueError("panel provenance does not describe one checkpoint")
    if evidence.sha(checkpoint) != first["checkpoint"]:
        raise ValueError("checkpoint bytes differ from the accepted seal")
    for partition, count in (("TRAIN", 96), ("TEST", 48)):
        rows, binding = panels[partition], bindings[partition]
        keys = tuple(key for key, _ in rows)
        if (binding["partition"] != partition or len(rows) != count
                or keys != tuple(sorted(set(keys)))
                or any(type(data) is not bytes or len(data) != 96 for _, data in rows)
                or binding["input_role"] != evidence.sha(evidence.canonical(
                    [(key, evidence.sha(data)) for key, data in rows]))):
            raise ValueError("released input panel mismatch")
        evidence.record("prediction", **binding, rows="0" * 64,
                        count=count, dtype="<f8", shape=[count, 2])
    if set(key for key, _ in panels["TRAIN"]) & set(key for key, _ in panels["TEST"]):
        raise ValueError("released panels overlap")

    theta = evidence.decode_checkpoint(checkpoint)
    outputs = {}
    for partition, rows in panels.items():
        predictions = []
        for key, data in rows:
            logits, _, _ = forward.logits_and_hidden(theta, unpack("<12d", data))
            predictions.append((key, pack("<2d", *logits), evidence.sha(data)))
        encoded = evidence.prediction_bytes(predictions)
        binding = bindings[partition]
        members = {"rows.json": encoded, "prediction.json": evidence.record(
            "prediction", **binding, rows=evidence.sha(encoded),
            count=len(rows), dtype="<f8", shape=[len(rows), 2])}
        seal = evidence.seal_bytes(members, "evaluator", binding["evaluator"], sequence, elapsed_ns(),
                                   evidence.sha(evidence.canonical(binding)))
        outputs[partition] = members, seal
    if sum(sum(map(len, members.values())) + len(seal)
           for members, seal in outputs.values()) > byte_limit:
        raise ValueError("prediction output exceeds the reserved bytes")
    output.mkdir()
    for partition, (members, seal) in outputs.items():
        used = sum(map(len, members.values())) + len(seal)
        evidence.publish(output / partition.lower(), members, seal, used)
    return {partition: seal for partition, (_, seal) in outputs.items()}
