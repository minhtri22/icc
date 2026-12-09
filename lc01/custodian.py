"""Private LC01 custodian functions. No draw or roster on import. Not in learner image."""
from itertools import combinations, permutations, product
from struct import pack
from cc03.evidence import canonical, sha

SYMMETRIC = ("0001", "0110", "0111", "1000", "1001", "1110")
ASYMMETRIC = ("0010", "0100", "1011", "1101")
MATCHINGS = (((1, 2), (3, 4)), ((1, 3), (2, 4)), ((1, 4), (2, 3)))


def unbiased_index(entropy, n):
    """Consume independent external random bytes; fixed width, rejection without modulo bias."""
    if type(entropy) is not bytes or type(n) is not int or n < 2:
        raise ValueError("invalid entropy or domain")
    width = ((n - 1).bit_length() + 7) // 8
    limit = (256 ** width // n) * n
    for offset in range(0, len(entropy) - width + 1, width):
        value = int.from_bytes(entropy[offset:offset+width], "big")
        if value < limit:
            return value % n, offset + width
    raise ValueError("entropy exhausted; do not resample based on results")


def table_assignment(index):
    if type(index) is not int or not 0 <= index < 2160:
        raise ValueError("table draw index")
    return tuple(t for s in combinations(SYMMETRIC, 2)
                 for a in combinations(ASYMMETRIC, 2)
                 for t in permutations(s+a))[index]


def split_assignment(index):
    if type(index) is not int or not 0 <= index < 36:
        raise ValueError("split draw index")
    return tuple(t for t in product(range(3), repeat=4) if len(set(t)) == 3)[index]


def encode(key):
    q, i, j, *x = key
    if (len(key) != 7 or any(type(v) is not int for v in key)
            or q not in range(4) or i not in range(1, 5)
            or j not in range(1, 5) or i == j or any(v not in (0, 1) for v in x)):
        raise ValueError("illegal key")
    return pack("<16d", *x, *(int(k == q) for k in range(4)),
                *(int(k == i) for k in range(1, 5)),
                *(int(k == j) for k in range(1, 5)))


def label(key, tables):
    q, i, j, *x = key
    return int(tables[q][2*x[i-1]+x[j-1]])


def partition(key, assignment):
    q, i, j, *_ = key
    return "TEST" if tuple(sorted((i, j))) in MATCHINGS[assignment[q]] else "TRAIN"


def commitment(table_index, split_index, entropy_provenance):
    if not entropy_provenance:
        raise ValueError("independent entropy provenance required")
    private = {"table_index": table_index, "split_index": split_index,
               "tables": table_assignment(table_index),
               "assignment": split_assignment(split_index),
               "entropy_provenance": entropy_provenance}
    return private, sha(canonical(private))


def roster(private, expected_digest):
    """Pure materialization kernel for a future authorized custodian; not a grant."""
    if sha(canonical(private)) != expected_digest:
        raise ValueError("commitment mismatch")
    if (tuple(private["tables"]) != table_assignment(private["table_index"])
            or tuple(private["assignment"]) != split_assignment(private["split_index"])):
        raise ValueError("draw mismatch")
    records = []
    for q, i, j in product(range(4), range(1, 5), range(1, 5)):
        if i == j:
            continue
        for bits in product(range(2), repeat=4):
            key = (q, i, j, *bits)
            records.append((key, partition(key, private["assignment"]),
                            encode(key), label(key, private["tables"])))
    return tuple(records)


def train_payload(records):
    """Call only after independent roster audit and separate TRAIN authority."""
    rows = [(encoded, target) for _, part, encoded, target in records if part == "TRAIN"]
    if len(rows) != 512:
        raise ValueError("TRAIN quota")
    return b"".join(row for row, _ in rows), bytes(target for _, target in rows)
