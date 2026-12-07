"""Custodian-only projection of the previously sealed, audited roster."""

from struct import pack

from cc03 import custodian, evidence


def release_panels(records, roster_sha256, release, train_sha256):
    """Called by the custodian after control has verified the exact release."""
    if release["roster"] != roster_sha256:
        raise PermissionError("roster seal does not match the admitted release")
    records = tuple(records)
    train, _ = custodian.train_payload(records)
    if evidence.sha(train) != train_sha256:
        raise ValueError("evaluation TRAIN differs from accepted acquisition TRAIN")
    panels = {"TRAIN": [], "TEST": []}
    previous = ()
    for key, partition, data, _ in records:
        key = tuple(key)
        if key <= previous or partition not in panels:
            raise ValueError("invalid sealed roster order or partition")
        if data != pack("<12d", *custodian.encode(key)):
            raise ValueError("sealed input encoding mismatch")
        panels[partition].append((key, data))
        previous = key
    if tuple(map(len, panels.values())) != (96, 48):
        raise ValueError("incomplete sealed roster")
    return {partition: tuple(rows) for partition, rows in panels.items()}
