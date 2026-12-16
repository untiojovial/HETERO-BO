"""Non-asymptotic confidence radii for the importance-weighted mask risks (Section 10).

Let ``X_i = D_i W_{i,m} >= 0`` i.i.d. with mean ``a_m``, second moment ``E X^2 <= s2`` and ``X <= b``.

* ``bernstein_radius``: two-sided Bernstein radius ``sqrt(2 s2 L / n) + 2 b L / (3 n)``; with
  ``L = q log 2 + log(2/gamma)`` it holds simultaneously for all ``2^q`` masks with prob. ``1 - gamma``.
  (Variance ``<= E X^2 <= s2``; ``|X - a_m| <= b`` because ``0 <= a_m <= 1 <= b``.)
* ``maurer_upper_radius``: one-sided radius for the *upper* confidence bound of ``a_m`` that needs no
  range bound at all (Maurer 2003): ``P(mean <= a_m - t) <= exp(-n t^2 / (2 E X^2))`` for non-negative
  ``X``.  With ``L = q log 2 + log(1/gamma)``: ``a_m <= mean_m + sqrt(2 s2 L / n)`` for all masks with
  probability ``1 - gamma``.  This removes the ``2^d / epsilon`` term from the safety certificate.
* ``maurer_fixed_target_radius``: the union over masks is unnecessary for *validity* of the certificate
  ``R_het <= max_m hat a_m + r``: it suffices to control the fixed (unknown) maximizing mask ``m*``,
  because ``max_m hat a_m >= hat a_{m*}``.  Hence ``r = sqrt(2 s2 log(K/gamma) / n)`` with ``K`` the number of
  pre-specified certificate variants (truncation depths, box widths) combined by a union bound
  (audits/POPPER_report.md, finding B).  This controls only the type-I error (validity); the *precision*
  of the certificate depends on the upper tail of ``max_m hat a_m``, which is heavy (range ``2^d``).
"""

from __future__ import annotations

import math


def union_log_term(q: int, gamma: float, two_sided: bool) -> float:
    return q * math.log(2) + math.log((2 if two_sided else 1) / gamma)


def bernstein_radius(n: int, s2: float, b: float, q: int, gamma: float) -> float:
    L = union_log_term(q, gamma, two_sided=True)
    return math.sqrt(2 * s2 * L / n) + 2 * b * L / (3 * n)


def maurer_upper_radius(n: int, s2: float, q: int, gamma: float) -> float:
    L = union_log_term(q, gamma, two_sided=False)
    return math.sqrt(2 * s2 * L / n)


def sample_size_maurer(eps: float, s2: float, q: int, gamma: float) -> int:
    """Smallest ``n`` with ``maurer_upper_radius <= eps``: ``ceil(2 s2 (q log 2 + log 1/gamma) / eps^2)``."""
    return math.ceil(2 * s2 * union_log_term(q, gamma, two_sided=False) / eps**2)


def sample_size_bernstein(eps: float, s2: float, b: float, q: int, gamma: float) -> int:
    n = 1
    while bernstein_radius(n, s2, b, q, gamma) > eps:
        n *= 2
    lo, hi = n // 2, n
    while lo + 1 < hi:
        mid = (lo + hi) // 2
        if bernstein_radius(mid, s2, b, q, gamma) > eps:
            lo = mid
        else:
            hi = mid
    return hi


def maurer_fixed_target_radius(n: int, s2: float, gamma: float, variants: int = 1) -> float:
    """``sqrt(2 s2 log(variants/gamma) / n)``: valid radius for ``R_het <= max_m hat a_m + r``."""
    return math.sqrt(2 * s2 * math.log(variants / gamma) / n)
