"""My own tests for cassava_mc.py. Run with:  python -m pytest -q"""

import math
import random

import pytest

import cassava_mc as mc


# ---- triangular_from_u ------------------------------------------------------
def test_triangular_endpoints():
    assert mc.triangular_from_u(0.0, 8, 12, 16) == 8
    assert mc.triangular_from_u(0.999999999, 8, 12, 16) == pytest.approx(16, abs=1e-3)


def test_triangular_mode_is_where_u_equals_f_of_mode():
    # for 8/12/16 the mode sits exactly halfway, so u = 0.5 gives the mode
    assert mc.triangular_from_u(0.5, 8, 12, 16) == pytest.approx(12)
    # price: F(80) = (80-60)/(110-60) = 0.4
    assert mc.triangular_from_u(0.4, 60, 80, 110) == pytest.approx(80)


def test_triangular_stays_in_range_and_matches_mean():
    rng = random.Random(1)
    xs = [mc.triangular_from_u(rng.random(), 60, 80, 110) for _ in range(50_000)]
    assert min(xs) >= 60 and max(xs) <= 110
    assert sum(xs) / len(xs) == pytest.approx((60 + 80 + 110) / 3, abs=0.3)


def test_triangular_rejects_bad_parameters():
    with pytest.raises(ValueError):
        mc.triangular_from_u(0.5, 10, 5, 8)
    with pytest.raises(ValueError):
        mc.triangular_from_u(0.5, 8, 8, 8)


# ---- profit -----------------------------------------------------------------
def test_profit_values():
    assert mc.profit(12, 80) == 220          # 12*80 - 500 - 12*20
    assert mc.profit(8, 60) == -180          # worst case
    assert mc.profit(16, 110) == 940         # best case: 1760 - 500 - 320


# ---- probability_of_loss ----------------------------------------------------
def test_probability_of_loss():
    assert mc.probability_of_loss([-1, 1, 2, -5]) == 0.5
    assert mc.probability_of_loss([0, 10]) == 0.0      # exactly zero is not a loss
    assert mc.probability_of_loss([-3, -2]) == 1.0


def test_probability_of_loss_empty():
    with pytest.raises(ValueError):
        mc.probability_of_loss([])


# ---- simulate_loss_probability ---------------------------------------------
def test_same_seed_same_answer():
    a = mc.simulate_loss_probability(2000, seed=5)
    b = mc.simulate_loss_probability(2000, seed=5)
    assert a == b


def test_recipe_is_followed_exactly():
    # rebuild the recipe by hand: Random(seed), yield first, price second
    rng = random.Random(123)
    profits = []
    for _ in range(500):
        y = mc.triangular_from_u(rng.random(), 8, 12, 16)
        p = mc.triangular_from_u(rng.random(), 60, 80, 110)
        profits.append(mc.profit(y, p))
    assert mc.simulate_loss_probability(500, seed=123) == mc.probability_of_loss(profits)


def test_probability_is_between_0_and_1_and_big_run_is_close():
    p = mc.simulate_loss_probability(10_000, seed=mc.SEED)
    assert 0 <= p <= 1
    assert p == pytest.approx(0.036, abs=0.01)


def test_lower_price_means_more_loss():
    low = mc.simulate_loss_probability(5000, seed=3, price_mode=65)
    high = mc.simulate_loss_probability(5000, seed=3, price_mode=100)
    assert low > high


# ---- standard_error and confidence_interval --------------------------------
def test_standard_error():
    assert mc.standard_error(0.5, 100) == 0.05
    assert mc.standard_error(0.0, 100) == 0.0
    assert mc.standard_error(0.04, 10_000) == round(math.sqrt(0.04 * 0.96 / 10_000), 4)


def test_standard_error_shrinks_with_more_trials():
    assert mc.standard_error(0.1, 10_000) < mc.standard_error(0.1, 100)


def test_confidence_interval():
    low, high = mc.confidence_interval(0.5, 100)
    assert low == pytest.approx(0.402)
    assert high == pytest.approx(0.598)
    assert low < 0.5 < high
