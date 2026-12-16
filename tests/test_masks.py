from fractions import Fraction as F
from itertools import product

from hypothesis import given, settings, strategies as st

from heterobo.coupling import certified_max
from heterobo.masks import (all_masks, bernstein, box_extrema, diagonal_coefficients, diagonal_kernel_dimension,
                            multiaffine, vertex_extrema)

coef = st.fractions(min_value=0, max_value=1, max_denominator=50)


@given(st.integers(1, 5).flatmap(lambda q: st.tuples(st.just(q), st.lists(coef, min_size=2**q, max_size=2**q))),
       st.data())
@settings(max_examples=150, deadline=None)
def test_vertex_extrema_and_diagonal(qa, data):
    q, vals = qa
    a = dict(zip(all_masks(q), vals))
    rho = data.draw(st.lists(st.fractions(0, 1, max_denominator=20), min_size=q, max_size=q))
    lo, hi = vertex_extrema(a)
    v = multiaffine(a, rho)
    assert lo <= v <= hi
    r = rho[0]
    assert multiaffine(a, [r] * q) == bernstein(diagonal_coefficients(a), r)


def test_box_extrema_on_vertices():
    a = {m: F(sum(m) * (-1) ** m[0] + 3, 7) for m in all_masks(3)}
    lower, upper = [F(1, 4)] * 3, [F(3, 4), F(1, 2), F(1)]
    lo, hi = box_extrema(a, lower, upper)
    grid = [F(i, 8) for i in range(9)]
    for p in product(grid, repeat=3):
        if all(l <= x <= u for x, l, u in zip(p, lower, upper)):
            assert lo <= multiaffine(a, p) <= hi


def test_kernel_dimension_and_example_5_2():
    assert diagonal_kernel_dimension(26) == 67108837
    q = 8
    a = {m: F(int(m == (1, 1, 1, 1, 0, 0, 0, 0))) for m in all_masks(q)}
    b = diagonal_coefficients(a)
    lo, hi, arg = certified_max(b, F(1, 10**12))
    assert lo == hi == F(1, 256) and arg == F(1, 2)
    assert vertex_extrema(a)[1] == 1
