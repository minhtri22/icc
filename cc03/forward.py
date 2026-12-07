"""Inference kernels shared with the read-only CC03 evaluator."""

import math


PARAMETERS = 1922


def finite(value):
    if not math.isfinite(value):
        raise ArithmeticError("nonfinite CC03 intermediate")
    return value


def affine(weights, bias, inputs):
    if len(weights) != len(inputs):
        raise ValueError("affine operand shape")
    total = 0.0
    for weight, value in zip(weights, inputs):
        total = finite(total + finite(weight * value))
    return finite(total + bias)


def relu(value):
    return value if finite(value) > 0.0 else 0.0


def logits_and_hidden(theta, features):
    if len(theta) != PARAMETERS or len(features) != 12:
        raise ValueError("invalid reference shape")
    if any(type(x) is not float or x not in (0.0, 1.0) for x in features):
        raise ValueError("expected binary64 binary features")
    pre = tuple(affine(theta[h * 12:(h + 1) * 12], theta[1536 + h], features)
                for h in range(128))
    active = tuple(map(relu, pre))
    logits = tuple(affine(theta[1664 + k * 128:1664 + (k + 1) * 128],
                          theta[1920 + k], active) for k in range(2))
    return logits, pre, active
