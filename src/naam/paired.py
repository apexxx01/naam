"""Paired significance and power for the holdout gate.

Arm 4 and arm 2 answer the **same** 336 rows, so the two accuracies are two
measurements on one sample, not two independent samples. Treating 268/336 vs
253/336 as independent would overstate the evidence; the honest test is McNemar's
*exact* test on the discordant rows only:

* ``model_only`` — rows arm 4 gets right and arm 2 misses.
* ``arm2_only`` — rows arm 2 gets right and arm 4 misses.

Under the null that the two arms are equally likely to win a discordant row, the
smaller count is Binomial(n_discordant, 0.5), and the two-sided exact p-value is
``2 * P(X <= min(model_only, arm2_only))``.

The power figure answers the question the 336-row holdout keeps raising: at this
effect size, how many sealed rows would a 95 %-significant result *typically*
need? It is a normal approximation to McNemar (the same one the bootstrap CI uses
row-wise), reported with that approximation stated, not as a simulation.
"""

from __future__ import annotations

from math import comb, erf, sqrt
from typing import Sequence

Z_95 = 1.959963984540054
Z_POWER = 0.8416212335729143  # 80 % power


def discordant_counts(
    model_hits: Sequence[bool], baseline_hits: Sequence[bool]
) -> tuple[int, int]:
    """Rows only the model gets right, and rows only the baseline gets right."""
    if len(model_hits) != len(baseline_hits):
        raise ValueError("discordant counts need two equal-length hit vectors")
    model_only = sum(1 for m, b in zip(model_hits, baseline_hits) if m and not b)
    arm2_only = sum(1 for m, b in zip(model_hits, baseline_hits) if b and not m)
    return model_only, arm2_only


def mcnemar_exact_p(model_only: int, arm2_only: int) -> float:
    """Two-sided exact McNemar p-value on the discordant rows only."""
    if model_only < 0 or arm2_only < 0:
        raise ValueError("discordant counts cannot be negative")
    trials = model_only + arm2_only
    if trials == 0:
        return 1.0
    low = min(model_only, arm2_only)
    tail = sum(comb(trials, i) for i in range(low + 1)) / 2**trials
    return min(1.0, 2.0 * tail)


def _normal_cdf(value: float) -> float:
    return 0.5 * (1.0 + erf(value / sqrt(2.0)))


def _delta_and_se(
    model_only: int, arm2_only: int, rows: int
) -> tuple[float, float]:
    if rows <= 0:
        raise ValueError("paired power needs at least one row")
    p01 = model_only / rows
    p10 = arm2_only / rows
    delta = (model_only - arm2_only) / rows
    variance = (p01 + p10 - delta * delta) / rows
    return delta, sqrt(max(variance, 0.0))


def power_at(model_only: int, arm2_only: int, rows: int) -> float:
    """Approximate two-sided power of McNemar at this n and this effect."""
    delta, se = _delta_and_se(model_only, arm2_only, rows)
    if se == 0.0:
        return 1.0 if delta > 0.0 else 0.05
    z_stat = delta / se
    if z_stat >= 0.0:
        return min(1.0, _normal_cdf(z_stat - Z_95))
    return _normal_cdf(z_stat + Z_95)


def rows_for_power(
    model_only: int, arm2_only: int, rows: int, target_power: float = 0.80
) -> int | None:
    """Sealed rows a significant result would typically need at this effect size.

    Returns ``None`` when the point estimate is not positive (no effect to power
    for), which is the honest answer for a wash rather than a large number.
    """
    if not 0.5 < target_power < 1.0:
        raise ValueError("target_power must be in (0.5, 1)")
    delta, se = _delta_and_se(model_only, arm2_only, rows)
    if delta <= 0.0:
        return None
    z_target = {0.8: Z_POWER}.get(round(target_power, 2), Z_POWER)
    required = rows * ((Z_95 + z_target) * se / delta) ** 2
    return int(round(required))
