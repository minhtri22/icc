"""Canonical CC03 evidence and exclusive, readback-checked seal publication."""

import json
import math
import os
import re
from hashlib import sha256
from struct import pack, unpack


SCHEMAS = {
    "admission": "parent source_manifest runtime config roles budget schema split roster train_release independent_audit grants qualification",
    "runtime": "executable libraries platform cpu arithmetic threads environment",
    "role_access": "seq active_ns role principal phase operation result policy",
    "step": "seed step before after loss_fp64le work resource_seq",
    "checkpoint": "seed update source config runtime train_release parameters journal sequence",
    "checkpoint_transition": "seed update event sequence journal parameters",
    "acquisition_terminal": "seed update event sequence journal status initial_seal final_seal",
    "acquisition_closure": "event sequence journal journal_snapshot",
    "prediction": ("seed update partition checkpoint roster input_role evaluator source config runtime "
                   "authorization rows count dtype shape"),
    "correctness": ("prediction_seal verifier seed update partition status rows faults "
                    "pairs denominators diagnostics"),
    "outcome": "admission terminal seed_decisions faults aggregate",
    "resource": "seq active_ns phase seed checkpoint partition action reservations attempted completed peaks",
    "terminal": "phase status grant reason withheld scope admission work peaks active_ns evidence absent cleanup",
}
SCHEMAS = {kind: frozenset(fields.split()) for kind, fields in SCHEMAS.items()}
PREDICTION_BINDINGS = SCHEMAS["prediction"] - {"rows", "count", "dtype", "shape"}
SCHEMA_V02 = {"checkpoint", "checkpoint_transition", "acquisition_terminal",
              "acquisition_closure", "prediction", "correctness"}


def canonical(value):
    return (json.dumps(value, ensure_ascii=True, sort_keys=True, separators=(",", ":"),
                       allow_nan=False) + "\n").encode("ascii")


def record(kind, **fields):
    if kind not in SCHEMAS or fields.keys() != SCHEMAS[kind]:
        raise ValueError("CC03 evidence schema mismatch")
    if kind == "prediction":
        _validate_prediction(fields)
    version = 2 if kind in SCHEMA_V02 else 1
    return canonical({"schema": f"icc-cc03/{kind}/{version}", **fields})


def _validate_prediction(fields):
    counts = {"TRAIN": 96, "TEST": 48}
    partition = fields["partition"]
    if (type(fields["seed"]) is not int or fields["seed"] not in (17, 42, 91)
            or type(fields["update"]) is not int or fields["update"] not in (0, 2000)
            or partition not in counts or type(fields["count"]) is not int
            or fields["count"] != counts[partition] or fields["dtype"] != "<f8"
            or type(fields["shape"]) is not list or any(type(n) is not int for n in fields["shape"])
            or fields["shape"] != [fields["count"], 2]
            or type(fields["evaluator"]) is not str or not fields["evaluator"]):
        raise ValueError("metadata bảng dự đoán ngoài hợp đồng")
    for key in ("checkpoint", "roster", "input_role", "source", "config",
                "runtime", "authorization", "rows"):
        if type(fields[key]) is not str or not re.fullmatch(r"[0-9a-f]{64}", fields[key]):
            raise ValueError("thiếu mã băm ràng buộc bảng dự đoán")


def prediction_header(data, expected):
    """Đọc lại metadata chuẩn và đối chiếu nguồn gốc do bên giám sát xác nhận."""
    parsed = json.loads(data)
    if type(parsed) is not dict or expected.keys() != PREDICTION_BINDINGS:
        raise ValueError("thiếu ràng buộc bảng dự đoán")
    schema = parsed.pop("schema", None)
    if schema != "icc-cc03/prediction/2" or record("prediction", **parsed) != data:
        raise ValueError("metadata bảng dự đoán không chuẩn")
    if any(parsed[key] != value for key, value in expected.items()):
        raise ValueError("provenance bảng dự đoán không khớp")
    return parsed


def sha(data):
    return sha256(data).hexdigest()


def checkpoint_bytes(theta):
    if len(theta) != 1922 or any(type(v) is not float or not math.isfinite(v) for v in theta):
        raise ValueError("invalid checkpoint parameters")
    return pack("<1922d", *theta)


def decode_checkpoint(data):
    if type(data) is not bytes or len(data) != 1922 * 8:
        raise ValueError("invalid checkpoint size")
    theta = unpack("<1922d", data)
    if not all(map(math.isfinite, theta)):
        raise ValueError("nonfinite checkpoint")
    return theta


def prediction_bytes(rows):
    """Giữ byte quan sát được, kể cả sai độ dài, NaN và liên kết sai."""
    return canonical([[key, logits.hex() if type(logits) is bytes else logits, input_sha]
                      for key, logits, input_sha in rows])


def prediction_rows(data):
    decoded = json.loads(data)
    rows = tuple((tuple(key), bytes.fromhex(logits), digest) for key, logits, digest in decoded)
    if prediction_bytes(rows) != data:
        raise ValueError("noncanonical prediction rows")
    return rows


def _member_path(root, name):
    if not re.fullmatch(r"[a-z][a-z0-9_-]{0,63}\.[a-z0-9]{1,8}", name):
        raise ValueError("invalid evidence member name")
    return root / name


def _read_exact(path, size):
    if path.is_symlink():
        raise ValueError("evidence member is a symlink")
    with path.open("rb") as handle:
        data = handle.read(size + 1)
    if len(data) != size:
        raise ValueError("evidence size mismatch")
    return data


def seal_bytes(members, role, principal, sequence, active_ns, binding):
    """Seal a prebounded immutable member set under a separately recorded role."""
    if not members or not role or not principal or not binding or sequence < 0 or active_ns < 0:
        raise ValueError("unbound seal")
    index = [{"name": name, "bytes": len(data), "sha256": sha(data)}
             for name, data in sorted(members.items())]
    return canonical({"schema": "icc-cc03/seal/1", "members": index, "role": role,
                      "principal": principal, "sequence": sequence,
                      "active_ns": active_ns, "binding": binding})


def readback(root, expected_seal, byte_limit):
    if len(expected_seal) > byte_limit:
        raise ValueError("seal byte limit")
    recorded = _read_exact(root / "seal.json", len(expected_seal))
    if recorded != expected_seal:
        raise ValueError("seal mismatch")
    index = json.loads(recorded)
    if index["schema"] != "icc-cc03/seal/1":
        raise ValueError("unknown seal schema")
    consumed = len(recorded)
    contents = {}
    for item in index["members"]:
        name, size = item["name"], item["bytes"]
        if type(size) is not int or size < 0 or name in contents or name == "seal.json":
            raise ValueError("invalid seal member")
        consumed += size
        if consumed > byte_limit:
            raise ValueError("member byte limit")
        data = _read_exact(_member_path(root, name), size)
        if sha(data) != item["sha256"]:
            raise ValueError("member digest mismatch")
        contents[name] = data
    return contents


def _write_exclusive(path, data):
    with path.open("xb") as handle:
        if handle.write(data) != len(data):
            raise OSError("short evidence write")
        handle.flush()
        os.fsync(handle.fileno())


def publish(root, members, seal, reserved_bytes):
    """Use a new, private allocation. A failed publication is retained, never retried."""
    names = [_member_path(root, n) for n in members]
    if {"seal.json", "pending.seal"} & members.keys():
        raise ValueError("reserved member name")
    if sum(map(len, members.values())) + len(seal) > reserved_bytes:
        raise ValueError("insufficient reserved output bytes")
    info = json.loads(seal)
    arguments = (info["role"], info["principal"], info["sequence"], info["active_ns"], info["binding"])
    if seal != seal_bytes(members, *arguments):
        raise ValueError("seal does not describe exact input bytes")
    root.mkdir()
    for path, data in zip(names, members.values()):
        _write_exclusive(path, data)
        if _read_exact(path, len(data)) != data:
            raise OSError("member readback differs")
    pending = root / "pending.seal"
    _write_exclusive(pending, seal)
    os.link(pending, root / "seal.json")
    pending.unlink()
    readback(root, seal, reserved_bytes)
    return sha(seal)
