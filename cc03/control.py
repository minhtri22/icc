"""CC03-only entry policy and preventive reservation accounting."""

from dataclasses import dataclass, replace


SEEDS = (17, 42, 91)
GIB = 1 << 30
MIB = 1 << 20

# Source copied into separate OS-controlled role images after authorization.
# The learner receives only the entries below and audited binary X/y.
ROLES = {
    "custodian": (("custodian.py", "evidence.py"), ("private-custody",), ("private-custody", "train-release")),
    "learner": (("forward.py", "reference.py"), ("train-release",), ("acquisition-private",)),
    "evaluator": (("evidence.py", "forward.py"), ("sealed-checkpoints", "released-eval-inputs"), ("predictions",)),
    "verifier": (("evidence.py", "verifier.py"), ("authorized-audit-inputs", "sealed-predictions"), ("verifier-output",)),
    "control": (("adjudication.py", "control.py", "evidence.py"),
                ("authority", "role-receipts", "resource-receipts"), ("control-journal",)),
}
REQUIRED_DENIALS = {
    "custodian": ("network", "evaluator-feedback"),
    "learner": ("network", "heldout-read", "heldout-list", "custody-read", "oracle-import",
                "sibling-state", "evaluator-feedback", "sealed-checkpoint-write"),
    "evaluator": ("network", "early-heldout-access", "sealed-checkpoint-write", "optimizer-state"),
    "verifier": ("network", "learner-source-import", "prediction-write", "checkpoint-write"),
    "control": ("network", "learner-private-tensors", "unreleased-heldout"),
}


def _digest(value):
    return (type(value) is str and len(value) == 64
            and all(digit in "0123456789abcdef" for digit in value))


def role_policy(bindings):
    """Check complete observed bindings received from the trusted OS supervisor."""
    if bindings.keys() != ROLES.keys():
        raise ValueError("incomplete role roster")
    principals = set()
    for role, (source, reads, writes) in ROLES.items():
        binding = bindings[role]
        principal = binding["principal"]
        if (not principal or principal in principals or tuple(binding["source"]) != source
                or tuple(binding["read_roots"]) != reads or tuple(binding["write_roots"]) != writes
                or set(binding["denials"]) != set(REQUIRED_DENIALS[role])
                or not all(_digest(binding[key]) for key in (
                    "policy_receipt", "source_sha256", "dependencies_sha256",
                    "denial_receipt", "clean_environment_receipt"))):
            raise ValueError("missing or inconsistent OS role binding")
        principals.add(principal)


def checkpoint_history(seed, journal_id, first, last, initial, final, terminal):
    """Đối chiếu các mốc đã đọc lại từ nhật ký chuyển trạng thái tin cậy."""
    entries = (initial, first, last, final, terminal)
    expected = (("CHECKPOINT_SEAL", 0), ("OPTIMIZER_START", 1),
                ("OPTIMIZER_COMMIT", 2000), ("CHECKPOINT_SEAL", 2000),
                ("ACQUISITION_TERMINAL", 2000))
    if not _digest(journal_id) or any(
            item["seed"] != seed or item["journal"] != journal_id
            or (item["event"], item["update"]) != kind or type(item["update"]) is not int
            or type(item["sequence"]) is not int or item["sequence"] < 0
            for item, kind in zip(entries, expected)):
        raise PermissionError("checkpoint hoặc sự kiện không khớp nhật ký")
    sequences = tuple(item["sequence"] for item in entries)
    if tuple(sorted(set(sequences))) != sequences:
        raise PermissionError("checkpoint update-0 phải niêm phong trước optimizer")
    if (not all(_digest(value) for value in (initial["sha256"], final["sha256"],
                                           initial["parameters"], final["parameters"],
                                           terminal["receipt"]))
            or initial["parameters"] != first["parameters"]
            or final["parameters"] != last["parameters"]
            or terminal["initial_seal"] != initial["sha256"]
            or terminal["final_seal"] != final["sha256"]
            or terminal["status"] != "COMPLETE"):
        raise PermissionError("bằng chứng checkpoint hoặc trạng thái kết thúc không khớp")
    return sequences


def require_test_release(closure, terminal, seals, release, journal=None):
    """Xác nhận trình tự trên bằng chứng đã xác thực, chưa cấp quyền thực thi."""
    expected = {(seed, update) for seed in SEEDS for update in (0, 2000)}
    try:
        if (not closure or not journal or not release or terminal.keys() != set(SEEDS)
                or journal["seeds"].keys() != set(SEEDS) or seals.keys() != expected
                or not _digest(closure["receipt"]) or not _digest(release["receipt"])
                or closure["event"] != "ACQUISITION_CLOSED" or release["phase"] != "PR06"):
            raise PermissionError("TEST vẫn khóa")
        # Danh tính có trước checkpoint, mã băm bản chụp có sau terminal cuối.
        journal_id = journal["identity_sha256"]
        snapshot = journal["snapshot_sha256"]
        if not _digest(snapshot) or snapshot == journal_id:
            raise PermissionError("thiếu bản chụp bất biến của nhật ký acquisition")
        observed = []
        previous_terminal = -1
        for seed in SEEDS:
            first, last = journal["seeds"][seed]
            sequences = checkpoint_history(
                seed, journal_id, first, last, seals[seed, 0], seals[seed, 2000], terminal[seed])
            if previous_terminal >= sequences[1]:
                raise PermissionError("các khoảng acquisition chồng nhau hoặc sai thứ tự seed")
            previous_terminal = sequences[-1]
            observed.extend(sequences)
        if (len(set(observed)) != len(observed)
                or type(closure["sequence"]) is not int or type(release["sequence"]) is not int
                or not max(observed) < closure["sequence"] < release["sequence"]
                or closure["journal"] != journal_id or release["journal"] != journal_id
                or closure["journal_snapshot"] != snapshot or release["journal_snapshot"] != snapshot
                or release["closure_receipt"] != closure["receipt"]
                or release["acquisition_receipts"] != tuple(terminal[s]["receipt"] for s in SEEDS)
                or release["seal_digests"] != tuple(seals[s, u]["sha256"] for s, u in sorted(expected))):
            raise PermissionError("quyền TEST không khớp nhật ký acquisition và checkpoint")
    except (KeyError, TypeError, AttributeError, ValueError) as exc:
        raise PermissionError("thiếu hoặc sai cấu trúc bằng chứng cấp quyền TEST") from exc


@dataclass(frozen=True)
class Work:
    updates: int = 0
    train_rows: int = 0
    score_rows: int = 0
    forward_batches: int = 0
    backward_batches: int = 0
    score_passes: int = 0
    artifact_bytes: int = 0
    active_ns: int = 0

    def __post_init__(self):
        if any(type(v) is not int or v < 0 for v in vars(self).values()):
            raise ValueError("work counters must be nonnegative integers")

    def plus(self, other):
        return Work(*(a + b for a, b in zip(vars(self).values(), vars(other).values())))

    def within(self, upper):
        return all(a <= b for a, b in zip(vars(self).values(), vars(upper).values()))


ASSAY = Work(6000, 576000, 864, 6000, 6000, 6, 256 * MIB, 1800 * 10**9)
TRAIN_UNIT = Work(1, 96, 0, 1, 1)
SCORE_UNIT = Work(score_rows=144, score_passes=1)
TERMINAL = Work(artifact_bytes=1 * MIB, active_ns=15 * 10**9)


class Budget:
    """Charge a conservative bound before work; only one unit may be in flight."""

    def __init__(self, limit, stop_reserve, max_rss, max_threads):
        if (not stop_reserve.within(limit) or stop_reserve.artifact_bytes <= 0
                or stop_reserve.active_ns <= 0 or type(max_rss) is not int or max_rss <= 0
                or type(max_threads) is not int or max_threads <= 0):
            raise ValueError("missing bounded terminal capacity")
        self.limit, self.stop_reserve = limit, stop_reserve
        self.max_rss, self.max_threads = max_rss, max_threads
        self.charged, self.attempted, self.completed = Work(), Work(), Work()
        self.in_flight, self.stop, self.invalid, self.terminal_started = None, None, None, False
        self.peak_rss, self.peak_threads, self.peak_disk, self.io_bytes = 0, 0, 0, 0

    def reserve(self, name, bound, rss_bound, thread_bound):
        if self.in_flight or self.stop or self.invalid or self.terminal_started:
            raise RuntimeError("closed, invalid or busy budget")
        if (not name or type(rss_bound) is not int or type(thread_bound) is not int
                or rss_bound <= 0 or thread_bound <= 0 or bound.active_ns <= 0):
            raise ValueError("unit requires positive pre-enforced bounds")
        total = self.charged.plus(bound).plus(self.stop_reserve)
        causes = [key for key, count in vars(total).items() if count > getattr(self.limit, key)]
        if rss_bound > self.max_rss:
            causes.append("rss")
        if thread_bound > self.max_threads:
            causes.append("threads")
        if causes:
            self.stop = name, tuple(causes)
            return False
        self.in_flight = name, bound, rss_bound, thread_bound
        self.charged = self.charged.plus(bound)
        return True

    def observe(self, used, completed, rss, threads, live_disk, io_bytes, fault=None):
        if not self.in_flight:
            raise RuntimeError("no reserved unit")
        name, bound, rss_bound, thread_bound = self.in_flight
        self.in_flight = None
        if any(type(n) is not int or n < 0 for n in (rss, threads, live_disk, io_bytes)):
            self.invalid = name, "missing-observation"
            raise ValueError("invalid resource observation")
        self.attempted = self.attempted.plus(used)
        self.peak_rss = max(self.peak_rss, rss)
        self.peak_threads = max(self.peak_threads, threads)
        self.peak_disk = max(self.peak_disk, live_disk)
        self.io_bytes += io_bytes
        if fault or not completed or (not used.within(bound) or rss > rss_bound
                                      or threads > thread_bound or live_disk > self.limit.artifact_bytes):
            self.invalid = name, fault or "incomplete-or-breached-unit"
            return False
        self.completed = self.completed.plus(used)
        return True

    def begin_cleanup(self):
        if self.in_flight or self.terminal_started:
            raise RuntimeError("closed or busy budget")
        self.terminal_started = True
        self.in_flight = "terminal-cleanup", self.stop_reserve, self.max_rss, self.max_threads
        self.charged = self.charged.plus(self.stop_reserve)

    def status(self, terminal_verified):
        if (self.invalid or not terminal_verified or self.in_flight
                or not self.terminal_started or not self.charged.within(self.limit)):
            return "INVALID"
        return "RESOURCE_LIMIT_UNRESOLVED" if self.stop else "COMPLETE"


class AssayOrder:
    """Authorize operation order within an admitted run; no worker is launched here."""

    def __init__(self):
        self.next_update = dict.fromkeys(SEEDS, 1)
        self.scored = set()

    def reserve_step(self, budget, seed, step, wall_ns, output_bytes, rss, threads):
        unfinished = next((s for s in SEEDS if self.next_update[s] <= 2000), None)
        if seed != unfinished or seed not in SEEDS or step != self.next_update[seed]:
            raise PermissionError("TRAIN seed/update order")
        return budget.reserve(f"train-{seed}-{step}", replace(
            TRAIN_UNIT, active_ns=wall_ns, artifact_bytes=output_bytes), rss, threads)

    def commit_step(self, budget, seed, step, observed, rss, threads, disk, io):
        if not budget.in_flight or budget.in_flight[0] != f"train-{seed}-{step}":
            raise RuntimeError("unmatched TRAIN reservation")
        full_unit = all(getattr(observed, k) == getattr(TRAIN_UNIT, k)
                        for k in ("updates", "train_rows", "score_rows", "forward_batches",
                                  "backward_batches", "score_passes"))
        if budget.observe(observed, full_unit, rss, threads, disk, io):
            self.next_update[seed] += 1
            return True
        return False

    def reserve_score(self, budget, seed, update, wall_ns, output_bytes, rss, threads, custody):
        require_test_release(*custody)
        if (seed not in SEEDS or update not in (0, 2000) or (seed, update) in self.scored
                or any(t != 2001 for t in self.next_update.values())):
            raise PermissionError("ineligible or repeated scoring pass")
        return budget.reserve(f"score-{seed}-{update}", replace(
            SCORE_UNIT, active_ns=wall_ns, artifact_bytes=output_bytes), rss, threads)

    def commit_score(self, budget, seed, update, observed, rss, threads, disk, io):
        if not budget.in_flight or budget.in_flight[0] != f"score-{seed}-{update}":
            raise RuntimeError("unmatched scoring reservation")
        full_unit = all(getattr(observed, k) == getattr(SCORE_UNIT, k)
                        for k in ("updates", "train_rows", "score_rows", "forward_batches",
                                  "backward_batches", "score_passes"))
        if budget.observe(observed, full_unit, rss, threads, disk, io):
            self.scored.add((seed, update))
            return True
        return False


def admit_live():
    """PR03 source and any subsequent synthetic qualification grant no assay access."""
    raise PermissionError("live custody, OS enforcement and Owner execution grant are unqualified")
