"""Generator and legal encoder. Keep this source outside the learner image."""

from itertools import permutations, product
from struct import pack


PAIRS = ((1, 2), (1, 3), (2, 3))


def split_index(entropy_bytes):
    for value in entropy_bytes:
        if type(value) is not int or not 0 <= value <= 255:
            raise ValueError("expected independent entropy bytes")
        if value < 252:
            return value % 6
    raise ValueError("no accepted entropy byte")


def encode(key):
    o, i, j, x1, x2, x3 = key
    if (any(type(value) is not int for value in key) or o not in (0, 1, 2)
            or i not in (1, 2, 3) or j not in (1, 2, 3) or i == j
            or any(x not in (0, 1) for x in (x1, x2, x3))):
        raise ValueError("illegal raw key")
    return (float(x1), float(x2), float(x3), *(float(k == o) for k in range(3)),
            *(float(k == i) for k in range(1, 4)), *(float(k == j) for k in range(1, 4)))


def label(key):
    o, i, j, *_ = key
    a, b = key[i + 2], key[j + 2]
    return (a * b, a + b - 2 * a * b, 1 - a * (1 - b))[o]


def roster(index):
    """Consume an externally authorized, previously committed private draw."""
    if type(index) is not int or not 0 <= index < 6:
        raise ValueError("invalid split index")
    held = tuple(permutations(PAIRS))[index]
    records = []
    for o, i, j, x1, x2, x3 in product(range(3), range(1, 4), range(1, 4), range(2), range(2), range(2)):
        if i != j:
            key = o, i, j, x1, x2, x3
            partition = "TEST" if tuple(sorted((i, j))) == held[o] else "TRAIN"
            records.append((key, partition, pack("<12d", *encode(key)), label(key)))
    return tuple(records)


def train_payload(audited_records):
    """Private release preparation; order and actual audit receipt are external bindings."""
    training = [(features, target) for _, partition, features, target in audited_records
                if partition == "TRAIN"]
    if len(training) != 96:
        raise ValueError("incomplete audited TRAIN release")
    return b"".join(row for row, _ in training), bytes(target for _, target in training)
