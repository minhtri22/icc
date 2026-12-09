"""LC01 bounds using generic CC03 reservation accounting.
No live launcher. A reservation is not OS enforcement or an execution grant.
"""
from cc03.control import Work, Budget, GIB, MIB

LIMIT = Work(6000,3072000,9216,6000,6000,12,64*MIB,1800*10**9)
TRAIN_UNIT = Work(1,512,0,1,1)
SCORE_UNIT = Work(score_rows=768,score_passes=1)
TERMINAL = Work(artifact_bytes=1*MIB,active_ns=60*10**9)


def new_budget():
    return Budget(LIMIT,TERMINAL,2*GIB,4)


def admit_live(*args, **kwargs):
    raise PermissionError("LC01 scientific roster, TRAIN and TEST are locked; no runtime grant")
