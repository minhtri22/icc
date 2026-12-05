"""CC03 V02 CPU binary64 kernels. Importing performs no assay work."""

import math
from _decimal import Context, Decimal
from _hashlib import openssl_sha256 as sha256
from struct import pack

from cc03.forward import PARAMETERS, affine, finite, logits_and_hidden

LAYERS = (("W1", 128, 12), ("W2", 2, 128))
SEEDS = (17, 42, 91)


def rounded_decimal(value):
    """Certify a binary64 rounding cell from a correctly rounded Decimal result."""
    if value.is_zero():
        return 0.0
    margin = Decimal((0, (1,), value.as_tuple().exponent))
    bounds = Context(prec=94)
    low = float(bounds.subtract(value, margin))
    high = float(bounds.add(value, margin))
    if pack("<d", low) != pack("<d", high):
        raise ArithmeticError("ambiguous binary64 rounding cell")
    return finite(low)


def exp_shift(x):
    if not math.isfinite(x) or x > 0:
        raise ArithmeticError("invalid max-shift operand")
    if x == 0.0:
        return 1.0
    if x < -800.0:
        return 0.0
    return rounded_decimal(Context(prec=90).exp(Decimal.from_float(x)))


def log_one_plus(x):
    if not 0.0 <= x <= 1.0:
        raise ArithmeticError("invalid log1p operand")
    operand = Context(prec=1200).add(Decimal(1), Decimal.from_float(x))
    return rounded_decimal(Context(prec=90).ln(operand))


def init_weight(seed, layer, index, fan_in, fan_out):
    message = f"ICC-CC03-V01|{seed}|{layer}|{index}".encode("ascii")
    k = int.from_bytes(sha256(message).digest()[:8], "big") >> 11
    u = k / (1 << 53)
    return (2.0 * u - 1.0) * math.sqrt(6.0 / (fan_in + fan_out))


def initialize(seed):
    if type(seed) is not int or seed not in SEEDS:
        raise ValueError("undeclared assay seed")
    parameters = []
    for layer, outputs, inputs in LAYERS:
        parameters.extend(init_weight(seed, layer, i, inputs, outputs)
                          for i in range(outputs * inputs))
        parameters.extend([0.0] * outputs)
    zero_moments = (0.0,) * PARAMETERS
    return tuple(parameters), zero_moments, zero_moments


def relu_vjp(value, incoming):
    finite(incoming)
    return incoming if finite(value) > 0.0 else 0.0


def affine_vjp_term(inputs, incoming):
    return tuple(finite(incoming * value) for value in inputs), finite(incoming)


def accumulate_row_vjp(gradient, features, pre, active, out, output_weights):
    """Cộng đóng góp của một hàng theo thứ tự W2/b2 rồi W1/b1 của V02."""
    n_inputs, n_hidden, n_outputs = len(features), len(pre), len(out)
    b1 = n_hidden * n_inputs
    w2 = b1 + n_hidden
    b2 = w2 + n_outputs * n_hidden
    if (len(active) != n_hidden or len(output_weights) != n_outputs * n_hidden
            or len(gradient) != b2 + n_outputs):
        raise ValueError("kích thước toán hạng VJP không khớp")
    for output, derivative in enumerate(out):
        weights, bias = affine_vjp_term(active, derivative)
        for hidden, term in enumerate(weights):
            offset = w2 + output * n_hidden + hidden
            gradient[offset] = finite(gradient[offset] + term)
        gradient[b2 + output] = finite(gradient[b2 + output] + bias)
    for hidden, value in enumerate(pre):
        coefficients = tuple(output_weights[k * n_hidden + hidden] for k in range(n_outputs))
        derivative = relu_vjp(value, affine(coefficients, 0.0, out))
        weights, bias = affine_vjp_term(features, derivative)
        for feature, term in enumerate(weights):
            offset = hidden * n_inputs + feature
            gradient[offset] = finite(gradient[offset] + term)
        gradient[b1 + hidden] = finite(gradient[b1 + hidden] + bias)


def mean_gradient(gradient, count):
    return tuple(value / count for value in gradient)


def loss_gradient(z0, z1, target):
    finite(z0)
    finite(z1)
    if type(target) is not int or target not in (0, 1):
        raise ValueError("invalid TRAIN label")
    top = 0 if z0 >= z1 else 1
    logits = (z0, z1)
    gap = finite(logits[top] - logits[1 - top])
    smaller_weight = exp_shift(-gap)
    denominator = 1.0 + smaller_weight
    probabilities = (1.0 / denominator, smaller_weight / denominator)
    p0, p1 = probabilities if top == 0 else probabilities[::-1]
    loss = finite(log_one_plus(smaller_weight) + (0.0 if target == top else gap))
    return loss, (p0 - int(target == 0), p1 - int(target == 1))


def batch_gradient(theta, rows, labels):
    if len(rows) != 96 or len(labels) != 96:
        raise ValueError("full audited TRAIN release required")
    total = 0.0
    gradient = [0.0] * PARAMETERS
    output_weights = theta[1664:1920]
    for features, target in zip(rows, labels):
        logits, pre, active = logits_and_hidden(theta, features)
        loss, out = loss_gradient(*logits, target)
        total = finite(total + loss)
        accumulate_row_vjp(gradient, features, pre, active, out, output_weights)
    return total / 96.0, mean_gradient(gradient, 96.0)


def bias_divisors(step):
    if type(step) is not int or not 1 <= step <= 2000:
        raise ValueError("invalid Adam step")
    beta1_power, beta2_power = 1.0, 1.0
    for _ in range(step):
        beta1_power *= 0.9
        beta2_power *= 0.999
    return 1.0 - beta1_power, 1.0 - beta2_power


def adam_scalar(theta, previous_m, previous_v, g, divisors):
    g2 = finite(g * g)
    m = finite(finite(0.9 * previous_m) + finite((1.0 - 0.9) * g))
    v = finite(finite(0.999 * previous_v) + finite((1.0 - 0.999) * g2))
    m_hat = finite(m / divisors[0])
    v_hat = finite(v / divisors[1])
    if previous_v < 0.0 or v_hat < 0.0:
        raise ArithmeticError("negative Adam second moment")
    numerator = finite(0.01 * m_hat)
    denominator = finite(math.sqrt(v_hat) + 1e-8)
    return finite(theta - finite(numerator / denominator)), m, v


def adam_transition(state, gradient, divisors):
    """Tạo đầy đủ theta, m, v mới trong bộ nhớ trước khi bàn giao để commit."""
    if not gradient or len(state) != 3 or any(len(v) != len(gradient) for v in state):
        raise ValueError("kích thước trạng thái và gradient không khớp")
    theta, m, v = state
    candidate = tuple(adam_scalar(w, a, b, g, divisors)
                      for w, a, b, g in zip(theta, m, v, gradient))
    return tuple(map(tuple, zip(*candidate)))


def update(state, rows, labels, step):
    """Build the complete candidate state in memory. The caller owns commit."""
    if any(len(member) != PARAMETERS for member in state) or len(state) != 3:
        raise ValueError("invalid Adam state")
    divisors = bias_divisors(step)
    loss, gradient = batch_gradient(state[0], rows, labels)
    return loss, adam_transition(state, gradient, divisors)
