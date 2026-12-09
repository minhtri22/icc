"""LC01 decision semantics. State classification is external evidence, not a grant."""
ARMS = ("A","B")
SEEDS = (113,227,349)
STATES = {"VALID","INVALID","UNRESOLVED","RESOURCE_LIMIT_UNRESOLVED"}


def axis(state, correct, total):
    if state not in STATES:
        raise ValueError("invalid evidence state")
    if state == "VALID":
        if type(correct) is not int or not 0 <= correct <= total:
            raise ValueError("invalid denominator")
        return "EXACT" if correct == total else "NONEXACT"
    if correct is not None:
        raise ValueError("no score for unavailable evidence")
    return state


def blockers(*states):
    for state in ("INVALID","UNRESOLVED","RESOURCE_LIMIT_UNRESOLVED"):
        if state in states:
            return state
    raise ValueError("expected unresolved evidence")


def joint(train, test, contrast):
    # Fully correct endpoints imply all deterministic joins must pass.
    if train == test == "EXACT" and contrast == "NONEXACT":
        return "INVALID"
    if train == "NONEXACT":
        return "ACQUISITION_FAILURE"
    if train == "EXACT" and test == "NONEXACT":
        return "RECOMBINATION_FAILURE"
    if train == test == contrast == "EXACT":
        return "EXACT"
    return blockers(train,test,contrast)


def seed(initial, final, route_initial, route_final):
    """Initial/final are joint native states from evidence. Route states are independent."""
    failures = {"ACQUISITION_FAILURE","RECOMBINATION_FAILURE"}
    if initial == "EXACT":
        learned = "UNRESOLVED"
    elif initial in failures:
        learned = "ACQUIRED" if final == "EXACT" else "CRITERION_NOT_MET" if final in failures else final
    else:
        learned = blockers(initial,final) if final not in failures | {"EXACT"} else blockers(initial)
    if final in failures or route_final == "NONEXACT":
        full = "FALSIFIED_SCOPED"
    elif learned == "ACQUIRED" and route_initial == "NONEXACT" and route_final == "EXACT":
        full = "PASS_SCOPED"
    else:
        values = [v for v in (initial,final,learned,route_initial,route_final)
                  if v in ("INVALID","UNRESOLVED","RESOURCE_LIMIT_UNRESOLVED")]
        if route_initial == "EXACT":
            values.append("UNRESOLVED")
        full = blockers(*values) if values else "UNRESOLVED"
    return {"native":final,"learned":learned,"route":route_final,"full":full}


def adjudicate(pairs, assay_invalid=False):
    """pairs: three ordered paired records with B full verdict and A final axes.
    Scope isolation/assay invalidity must already be adjudicated from provenance.
    """
    if len(pairs) != 3:
        raise ValueError("three paired records required")
    allowed = {"PASS_SCOPED","FALSIFIED_SCOPED","INVALID","UNRESOLVED","RESOURCE_LIMIT_UNRESOLVED"}
    B = [r["B_full"] for r in pairs]
    if any(b not in allowed for b in B):
        raise ValueError("invalid B verdict")
    if assay_invalid:
        return {"sufficiency":"INVALID","comparative":"INVALID","k":None}
    if "FALSIFIED_SCOPED" in B:
        return {"sufficiency":"FALSIFIED_SCOPED","comparative":"NOT_ESTABLISHED","k":None}
    if any(b != "PASS_SCOPED" for b in B):
        s = blockers(*B)
        return {"sufficiency":s,"comparative":s,"k":None}
    # Complete valid panels for both arms required, including acquisition/route evidence.
    panel = [r["comparison_state"] for r in pairs]
    if any(p not in STATES for p in panel):
        raise ValueError("invalid comparison state")
    if any(p != "VALID" for p in panel):
        return {"sufficiency":"PASS_SCOPED","comparative":blockers(*panel),"k":None}
    for r in pairs:
        if r["A_train"] not in ("EXACT","NONEXACT") or r["A_test"] not in ("EXACT","NONEXACT"):
            raise ValueError("complete A final axes required")
    k = sum(r["A_train"]=="EXACT" and r["A_test"]=="NONEXACT" for r in pairs)
    return {"sufficiency":"PASS_SCOPED","comparative":"SUPPORT_SCOPED" if k>=2 else "NOT_SUPPORTED","k":k}
