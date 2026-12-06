"""Targeted PR06 qualification; synthetic authorization, bytes and logits only."""

import json
import platform
import unittest
from itertools import product
from pathlib import Path
from struct import pack
from tempfile import TemporaryDirectory
from unittest.mock import patch

from cc03 import control, custodian, evidence, pr06_control as pr06
from cc03 import pr06_custody, pr06_evaluate, pr06_verify, verifier


ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
DIGEST = "a" * 64


def synthetic_panels():
    # Partition by selected bits as well as role pair: this cannot be any PR04 split.
    # Allocate each context to one of the three operators and preserve the contrast counts.
    pairs = ((1, 2), (1, 3), (2, 3))
    records = []
    for op, pair, chars in product(range(3), range(6), product(range(2), repeat=3)):
        i, j = ((1, 2), (1, 3), (2, 1), (2, 3), (3, 1), (3, 2))[pair]
        shift = int(chars[i - 1] == chars[j - 1])
        test_op = (pairs.index(tuple(sorted((i, j)))) + shift) % 3
        key = op, i, j, *chars
        value, data = verifier.raw(key)
        records.append((key, "TEST" if op == test_op else "TRAIN", data, value))
    return tuple(records)


def synthetic_authority(records):
    raw = evidence.canonical
    sha = evidence.sha
    journal_id, snapshot = "b" * 64, "c" * 64
    events, terminals, histories = [], {}, {}
    checkpoints, seed_receipts = [], []
    for index, seed in enumerate(control.SEEDS):
        start = index * 5
        common = {"seed": seed, "journal": journal_id}
        initial, final = [
            {**common, "event": "CHECKPOINT_SEAL", "update": update,
             "sequence": sequence, "sha256": sha(f"seal-{seed}-{update}".encode()),
             "parameters": sha(f"bytes-{seed}-{update}".encode())}
            for update, sequence in ((0, start + 1), (2000, start + 4))]
        events.extend((initial, final))
        checkpoints.extend({"seed": seed, "update": item["update"], "receipt_sha256": item["sha256"],
                            "checkpoint_sha256": item["parameters"]} for item in (initial, final))
        histories[str(seed)] = [
            {**common, "event": "OPTIMIZER_START", "update": 1, "sequence": start + 2,
             "parameters": initial["parameters"]},
            {**common, "event": "OPTIMIZER_COMMIT", "update": 2000, "sequence": start + 3,
             "parameters": final["parameters"]},
        ]
        terminal = {**common, "event": "ACQUISITION_TERMINAL", "update": 2000,
                    "sequence": start + 5, "status": "COMPLETE",
                    "initial_seal": initial["sha256"], "final_seal": final["sha256"],
                    "receipt": sha(f"terminal-{seed}".encode())}
        terminals[str(seed)] = terminal
        seed_receipts.append({"seed": seed, "receipt_sha256": terminal["receipt"]})
    closure = {"receipt": "d" * 64, "event": "ACQUISITION_CLOSED", "sequence": 16,
               "journal": journal_id, "journal_snapshot": snapshot}
    pr05_admission = raw({"roster": DIGEST})
    verified = raw({"status": "COMPLETE", "test": "LOCKED", "completed_updates": 6000,
                    "completed_train_rows": 576000, "journal_identity": journal_id,
                    "journal_snapshot": snapshot, "admission_sha256": sha(pr05_admission), "closure": closure,
                    "worker_terminal_sha256": DIGEST, "seal_events": events,
                    "terminals": terminals, "histories": histories})
    closeout = raw({"checkpoint_seals": checkpoints, "seed_terminal_receipts": seed_receipts,
                    "authority": {"journal_snapshot_sha256": snapshot,
                                  "worker_terminal_sha256": DIGEST,
                                  "admission_sha256": sha(pr05_admission), "closure_sha256": closure["receipt"],
                                  "verified_acquisition_sha256": sha(verified)}})
    proposal = raw({"schema": "icc-cc03/pr06-test-release-admission-proposal/1",
                    "parent": pr06.BASE, "owner_proposal_sha256": pr06.OWNER_PROPOSAL,
                    "pr05_closeout_sha256": sha(closeout), "execution_authorized": False,
                    "test": "LOCKED", "source_manifest_sha256": DIGEST, "allocation": pr06.ALLOCATION})
    train_x = sha(custodian.train_payload(records)[0])
    release = dict.fromkeys(("source", "runtime", "config", "roster", "resource_receipt",
                             "role_receipt"), DIGEST)
    release.update(schema="icc-cc03/pr06-test-release/1", phase="PR06", retry=0,
                   allocation=pr06.ALLOCATION, principals={role: "synthetic-" + role for role in (
                       "control", "custodian", "evaluator", "verifier")},
                   train_x=train_x, journal=journal_id, journal_snapshot=snapshot, sequence=18,
                   closure_receipt=closure["receipt"],
                   acquisition_receipts=[item["receipt_sha256"] for item in seed_receipts],
                   seal_digests=[item["receipt_sha256"] for item in checkpoints])
    authority = {"proposal": proposal, "release": raw(release), "closeout": closeout,
                 "verified": verified, "pr05_admission": pr05_admission}
    return train_x, checkpoints, authorize(authority)


def authorize(authority):
    grant = evidence.canonical({"schema": "icc-cc03/pr06-owner-test-grant/1",
                                "decision": "APPROVED", "phase": "PR06",
                                "test_release_authorized": True,
                                "evaluation_execution_authorized": True,
                                "proposal_sha256": evidence.sha(authority["proposal"]),
                                "release_sha256": evidence.sha(authority["release"])})
    return {**authority, "grant": grant, "trusted_grant_sha256": evidence.sha(grant)}


class SyntheticSupervisor:
    def __init__(self, root, records, checkpoints, fault=None):
        self.root, self.records, self.checkpoints = root, records, checkpoints
        self.fault = fault
        self.calls, self.forward_stubs, self.bindings = [], 0, {}

    def bind(self, release, root):
        self.calls.append("bind")
        if root != self.root or root.exists():
            raise PermissionError("synthetic allocation already used")
        return {"resource_receipt": release["resource_receipt"], "role_receipt": release["role_receipt"],
                "checkpoints": tuple(item["checkpoint_sha256"] for item in self.checkpoints)}

    def release(self, receipt, bound):
        self.calls.append("release")
        self.panels = pr06_custody.release_panels(self.records, DIGEST, receipt, receipt["train_x"])
        return self.observed(None, bound)

    def evaluate(self, receipt, key, checkpoint_sha256, bound):
        self.calls.append(key)
        seed, update = key
        bindings = {
            part: {"seed": seed, "update": update, "partition": part, "checkpoint": checkpoint_sha256,
                   "roster": receipt["roster"], "source": receipt["source"],
                   "config": receipt["config"], "runtime": receipt["runtime"],
                   "authorization": evidence.sha(evidence.canonical(receipt)),
                   "evaluator": receipt["principals"]["evaluator"],
                   "input_role": evidence.sha(evidence.canonical(
                       [(k, evidence.sha(data)) for k, data in rows]))}
            for part, rows in self.panels.items()}
        self.bindings[key] = bindings
        labels = {tuple(data): label for _, _, data, label in self.records}

        def fake_forward(theta, features):
            if theta is not None:
                raise AssertionError("fixture cannot use a model")
            self.forward_stubs += 1
            label = labels[tuple(pack("<12d", *features))]
            if update == 0 or (self.fault == "valid-negative" and seed == 17):
                return (0.0, -0.0), None, None
            return ((0.0, 1.0) if label else (1.0, 0.0)), None, None

        output = self.root / f"pred-{seed}-{update}"
        with patch.object(pr06_evaluate.evidence, "decode_checkpoint", return_value=None), \
                patch.object(pr06_evaluate.forward, "logits_and_hidden", side_effect=fake_forward):
            seals = pr06_evaluate.evaluate_checkpoint(
                f"bytes-{seed}-{update}".encode(), self.panels, bindings, output,
                receipt["sequence"] + len(self.calls), lambda: 1, bound.artifact_bytes)
        if self.fault == "modified-seal" and key == pr06.CHECKPOINTS[0]:
            (output / "test" / "rows.json").write_bytes(b"synthetic corruption")
        return self.observed(seals, bound, breached=self.fault == "overrun")

    def verify(self, release, predictions, bound):
        self.calls.append("verify")
        if self.forward_stubs != 864:
            raise AssertionError("verification before all twelve seals")
        keys = {part: tuple(key for key, _ in rows) for part, rows in self.panels.items()}
        result = {key: pr06_verify.verify_checkpoint(
            self.root / f"pred-{key[0]}-{key[1]}", seals, keys, self.bindings[key],
            release["principals"]["verifier"], pr06.PASS.artifact_bytes,
            self.root / f"verify-{key[0]}-{key[1]}", release["sequence"] + len(self.calls), 1,
            bound.artifact_bytes // len(predictions))
            for key, seals in predictions.items()}
        for key, (_, contrast, _) in result.items():
            pairs = json.loads(contrast)["pairs"]
            if self.fault == "modified-seal" and key == pr06.CHECKPOINTS[0]:
                if pairs is not None:
                    raise AssertionError("invalid panel acquired a denominator")
            elif len(pairs) != 268:
                raise AssertionError("incorrect contrast coverage")
        return self.observed(result, bound)

    def finalize(self, publish, bound):
        self.calls.append("terminal")
        return self.observed(publish(), bound)

    @staticmethod
    def observed(result, bound, breached=False):
        return (result, control.Work(score_passes=bound.score_passes, score_rows=bound.score_rows,
                                     active_ns=1, artifact_bytes=1024),
                pr06.RSS + 1 if breached else 1, 1, 1024, 1024)


class Qualification(unittest.TestCase):
    def setUp(self):
        self.records = synthetic_panels()
        self.train_x, self.checkpoints, self.authority = synthetic_authority(self.records)
        self.temp = TemporaryDirectory(dir=ROOT)
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name) / "run"

    def execute(self, fault=None, authority=None):
        supervisor = SyntheticSupervisor(self.root, self.records, self.checkpoints, fault)
        with patch.object(pr06, "CLOSEOUT", evidence.sha(self.authority["closeout"])), \
                patch.object(pr06, "TRAIN_X", self.train_x):
            result = pr06.run(self.root, supervisor, **(authority or self.authority))
        manifest = (self.root / "terminal" / "seal.json").read_bytes()
        self.assertEqual(result["terminal_sha256"], evidence.sha(manifest))
        receipt = evidence.readback(self.root / "terminal", manifest, control.MIB)
        return result, supervisor, {name: json.loads(data) for name, data in receipt.items()}

    def test_frozen_sources_and_published_scope(self):
        files = {
            "ICC_F1_PR03_CC03_NON_ROSTER_FIXTURE_MANIFEST_V04.json":
                "eb961eea2b91cf4099accc7b2769a3b3e850ea91b58f6de90639e2686d9c755d",
            "ICC_F1_PR06_CC03_EVALUATION_OWNER_ADMISSION_PROPOSAL_V01.json": pr06.OWNER_PROPOSAL,
            "ICC_F1_PR05_DISTINCT_ACQUISITION_ACCEPTANCE_CLOSEOUT_V01.json": pr06.CLOSEOUT,
        }
        for name, expected in files.items():
            self.assertEqual(evidence.sha((DOCS / name).read_bytes()), expected)
        manifest = json.loads((DOCS / next(iter(files))).read_bytes())
        for name, pin in manifest["source_and_config"].items():
            data = (ROOT / name).read_bytes()
            self.assertEqual((len(data), evidence.sha(data)), (pin["bytes"], pin["sha256"]))
        with self.assertRaises(PermissionError):
            control.admit_live()

    def test_ungranted_and_bad_chronology_open_nothing(self):
        missing = {**self.authority, "trusted_grant_sha256": None}
        with self.assertRaises(PermissionError):
            self.execute(authority=missing)
        for change in ({"sequence": 17}, {"journal_snapshot": "0" * 64},
                       {"seal_digests": list(reversed(json.loads(self.authority["release"])["seal_digests"]))}):
            bad = {**self.authority, "release": evidence.canonical({
                **json.loads(self.authority["release"]), **change})}
            with self.assertRaises(PermissionError):
                self.execute(authority=authorize(bad))
            self.assertFalse(self.root.exists())

    def test_six_checkpoints_and_all_contrasts(self):
        result, supervisor, evidence_files = self.execute()
        self.assertEqual(result["status"], "COMPLETE")
        self.assertEqual(supervisor.calls, ["bind", "release", *pr06.CHECKPOINTS, "verify", "terminal"])
        self.assertEqual(supervisor.forward_stubs, 864)
        self.assertEqual(evidence_files["outcome.json"]["aggregate"], "PASS_SCOPED")
        work = evidence_files["terminal.json"]["work"]
        self.assertEqual(work["completed"]["score_rows"], 864)
        self.assertEqual(work["charged"]["active_ns"], 210_000_000_000)
        self.assertEqual(work["charged"]["artifact_bytes"], 60 * control.MIB)
        with self.assertRaises(PermissionError):
            self.execute()

    def test_valid_negative_and_ties_are_retained(self):
        _, _, ledgers = self.execute("valid-negative")
        self.assertEqual(ledgers["outcome.json"]["aggregate"], "FALSIFIED_SCOPED")
        self.assertEqual(ledgers["outcome.json"]["seed_decisions"][0]["N"], "ACQUISITION_FAILURE")

    def test_corrupted_panel_invalidates_its_dependents(self):
        _, _, ledgers = self.execute("modified-seal")
        self.assertEqual(ledgers["outcome.json"]["aggregate"], "INVALID")
        self.assertEqual(ledgers["outcome.json"]["seed_decisions"][0]["claims"][0]["state"], "INVALID")

    def test_overrun_only_one_dispatch_and_terminal(self):
        result, supervisor, ledgers = self.execute("overrun")
        self.assertEqual(result["status"], "INVALID")
        self.assertEqual(supervisor.calls, ["bind", "release", pr06.CHECKPOINTS[0], "terminal"])
        self.assertEqual(ledgers["terminal.json"]["work"]["attempted"]["score_rows"], 144)
        self.assertEqual(ledgers["terminal.json"]["work"]["completed"]["score_rows"], 0)
        self.assertEqual(set(ledgers), {"terminal.json"})

    def test_preventive_reservation_stop_before_access(self):
        with patch.object(pr06, "PREPARE", control.Work(active_ns=196 * pr06.NS)):
            result, supervisor, ledgers = self.execute()
        self.assertEqual(result["status"], "RESOURCE_LIMIT_UNRESOLVED")
        self.assertEqual(supervisor.calls, ["bind", "terminal"])
        self.assertEqual(ledgers["terminal.json"]["withheld"], ["custodian-release", ["active_ns"]])


if __name__ == "__main__":
    print(json.dumps({"runtime": platform.python_version(), "platform": platform.platform(),
                      "live_model_forwards": 0, "heldout_access": 0,
                      "scope": "synthetic fixtures only"}, sort_keys=True), flush=True)
    unittest.main(verbosity=2)
