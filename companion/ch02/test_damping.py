"""Hand calculations and a second route. A test never writes a file the book prints."""
import math

from ch02 import damping as d


def test_halving_by_hand():
    # 80 -> 40 -> 20 -> 10 mm: three halvings = 30 oscillations
    r = 0.5 ** (1 / 10)
    assert math.isclose(d.amplitude(30, 80, r), 10)
    assert math.isclose(d.oscillations_until(10, 80, r), 30)


def test_one_millimetre():
    # 2^6 = 64 < 80 < 128 = 2^7: between 60 and 70 oscillations
    assert 63 < d.oscillations_until(1, 80, 0.5 ** 0.1) < 64


def test_period_small_damping():
    # series: 1 + x^2/2 with x = delta / 2 pi
    delta = 0.0693147
    assert math.isclose(d.period_factor(delta) - 1, (delta / (2 * math.pi)) ** 2 / 2, rel_tol=1e-3)


def test_formula_against_newton():
    delta = math.log(2) / 10
    c = d.damping_coefficient(1, 40, delta)
    peaks = d.simulate(1, 40, c, 0.0, 80, 12)
    for n, (_, x) in enumerate(peaks):
        assert math.isclose(x, d.amplitude(n, 80, math.exp(-delta)), rel_tol=1e-4)


def test_law_can_fail():
    # dry friction must NOT follow the constant ratio: it loses 4F/k each time
    peaks = [x for _, x in d.simulate(1, 40, 0.0, 0.04, 80, 10)]
    losses = [a - b for a, b in zip(peaks, peaks[1:])]
    assert all(math.isclose(v, 4.0, rel_tol=1e-3) for v in losses)
    # by hand: 76/80 = 0.950 at first, 40/44 = 0.909 at the tenth
    assert math.isclose(peaks[1] / peaks[0], 76 / 80, rel_tol=1e-3)
    assert math.isclose(peaks[10] / peaks[9], 40 / 44, rel_tol=1e-3)
