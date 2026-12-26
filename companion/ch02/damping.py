"""Chapter 2 (model chapter): how the amplitude and the period of a damped spring
balance change. Run it to write every number and plot the chapter uses:

    python companion/ch02/damping.py
"""
from __future__ import annotations

import csv
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from bookdata import ROOT, constant, publish, write_output  # noqa: E402


# [start: amplitude]
def amplitude(n, first, ratio):
    """Amplitude after n oscillations when each one multiplies it by ratio."""
    return first * ratio**n


def oscillations_until(limit, first, ratio):
    """Number of oscillations after which the amplitude equals limit."""
    return math.log(first / limit) / math.log(1 / ratio)
# [end: amplitude]


def period_factor(decrement):
    """T / T0 for a logarithmic decrement: sqrt(1 + (delta / 2 pi)^2)."""
    return math.sqrt(1 + (decrement / (2 * math.pi)) ** 2)


def damping_coefficient(mass, stiffness, decrement):
    """c (kg/s) that gives this decrement: delta = gamma T and gamma = c / 2m."""
    w0 = math.sqrt(stiffness / mass)
    gamma = w0 * decrement / math.sqrt(4 * math.pi**2 + decrement**2)
    return 2 * mass * gamma


def simulate(mass, stiffness, c, friction, first, cycles, steps=4000):
    """Peaks (time, displacement) found by stepping Newton's law with no formula for
    the motion: a = (-k x - c v - friction sign(v)) / m, fourth-order Runge-Kutta,
    each half swing started from rest. Units: kg, N/m, kg/s, N, mm (first)."""
    dt = 2 * math.pi * math.sqrt(mass / stiffness) / steps
    x, v, t, peaks = first / 1000, 0.0, 0.0, [(0.0, first)]
    for half in range(2 * cycles):
        side = 1.0 if x > 0 else -1.0             # it starts towards the centre
        if stiffness * abs(x) <= friction:        # friction holds it: no more motion
            break

        def acc(x_, v_):
            return (-stiffness * x_ - c * v_ + side * friction) / mass

        while True:
            k1x, k1v = v, acc(x, v)
            k2x, k2v = v + dt / 2 * k1v, acc(x + dt / 2 * k1x, v + dt / 2 * k1v)
            k3x, k3v = v + dt / 2 * k2v, acc(x + dt / 2 * k2x, v + dt / 2 * k2v)
            k4x, k4v = v + dt * k3v, acc(x + dt * k3x, v + dt * k3v)
            nx = x + dt / 6 * (k1x + 2 * k2x + 2 * k3x + k4x)
            nv = v + dt / 6 * (k1v + 2 * k2v + 2 * k3v + k4v)
            if nv * side > 0:                     # the velocity changed sign: a peak
                part = v / (v - nv)
                t += part * dt
                x += part * (nx - x)
                v = 0.0
                break
            x, v, t = nx, nv, t + dt
        if half % 2:
            peaks.append((t, x * 1000))
    return peaks


def write_csv(name, header, rows):
    folder = os.path.join(ROOT, "diagrams", "data")
    os.makedirs(folder, exist_ok=True)
    with open(os.path.join(folder, name), "w", encoding="utf-8", newline="") as fh:
        writer = csv.writer(fh, lineterminator="\n")
        writer.writerow(header)
        writer.writerows([[f"{v:.6g}" for v in row] for row in rows])


def main() -> None:
    m, k = constant("spring_mass"), constant("spring_stiffness")
    first, n_half = constant("first_amplitude"), constant("oscillations_to_half")
    ratio = 0.5 ** (1 / n_half)
    delta = -math.log(ratio)
    t0 = 2 * math.pi * math.sqrt(m / k)
    period = t0 * period_factor(delta)
    c = damping_coefficient(m, k, delta)
    wait = oscillations_until(1.0, first, ratio)
    fast_ratio = 0.5 ** (1 / 2)
    fast_wait = oscillations_until(1.0, first, fast_ratio)
    fast_period = t0 * period_factor(-math.log(fast_ratio))
    c_fast = damping_coefficient(m, k, -math.log(fast_ratio))

    write_output(__file__, "a_amplitude", [
        f"ratio of one oscillation          r = {ratio:.4f}  (loss {100 * (1 - ratio):.2f} %)",
        f"logarithmic decrement         delta = {delta:.5f}",
        "oscillations   amplitude (mm)",
        *[f"{n:12d}   {amplitude(n, first, ratio):10.2f}"
          for n in (0, 1, 10, 20, 30, 40, 60, 63, 64)],
        f"amplitude 1 mm after {wait:.2f} oscillations",
        f"period T = {period:.4f} s; 64 oscillations take {64 * period:.1f} s",
        f"with a vane (half in 2): r = {fast_ratio:.4f}, 1 mm after {fast_wait:.2f};"
        f" 13 take {13 * fast_period:.1f} s",
        f"vane amplitude after 12 and 13: {amplitude(12, first, fast_ratio):.2f}"
        f" and {amplitude(13, first, fast_ratio):.2f} mm",
        f"damping coefficient c = {c:.4f} kg/s; with the vane {c_fast:.3f} kg/s,"
        f" {c_fast / c:.2f} times",
    ])

    # second route: step Newton's law and read the peaks
    peaks = simulate(m, k, c, 0.0, first, 64)
    friction = (first / 2) / n_half * k / 4 / 1000       # loses 4 mm each oscillation
    rubbing = simulate(m, k, 0.0, friction, first, 30)
    write_output(__file__, "a_check", [
        "peak   formula (mm)   stepping Newton's law (mm)   dry friction (mm)",
        *[f"{n:4d}   {amplitude(n, first, ratio):10.4f}   {peaks[n][1]:22.4f}"
          f"   {rubbing[n][1] if n < len(rubbing) else 0:20.3f}" for n in (1, 5, 10, 15, 19, 30, 64)
          if n < len(peaks)],
        f"period from the peaks: {(peaks[-1][0] / 64):.6f} s; formula {period:.6f} s",
        f"friction force {friction:.4f} N; loss per oscillation"
        f" 4F/k = {4000 * friction / k:.2f} mm",
        f"dry friction: at rest after {len(rubbing) - 1} full oscillations,"
        f" last peak {rubbing[-1][1]:.2f} mm",
    ])

    rows = [(n, -math.log(0.5) / n, 100 * (period_factor(math.log(2) / n) - 1))
            for n in (0.5, 1, 2, 5, 10)]
    write_output(__file__, "b_period", [
        f"undamped period T0 = {t0:.5f} s; damped T = {period:.5f} s",
        "half after (oscillations)     delta   T longer than T0 by (%)",
        *[f"{n:25g} {d:9.4f} {p:18.4f}" for n, d, p in rows],
        f"after 64 oscillations the delay is {64 * (period / t0 - 1):.4f} of an oscillation"
        f" = {1000 * 64 * (period - t0):.1f} ms",
        f"gamma = {c / 2 / m:.5f} 1/s, omega0 = {2 * math.pi / t0:.4f} 1/s,"
        f" gamma/omega0 = {c / 2 / m / (2 * math.pi / t0):.4f}",
        f"no oscillation from c = 2 sqrt(k m) = {2 * math.sqrt(k * m):.2f} kg/s:"
        f" {2 * math.sqrt(k * m) / c:.0f} times this c",
    ])

    mass_error = 100 * (math.sqrt(1.01) - 1)
    d_bridge = math.log(12 / 3) / 40
    d_fork = math.log(2) / (440 * 2)
    write_output(__file__, "c_examples", [
        f"footbridge: delta = {d_bridge:.5f}; 12 to 1 mm in {math.log(12) / d_bridge:.1f}"
        " oscillations",
        f"1 % more mass: period {mass_error:.3f} % longer,"
        f" {mass_error / (100 * (period_factor(delta) - 1)):.0f} times the damping effect",
        f"tuning fork: delta = {d_fork:.3e}; period longer by"
        f" {period_factor(d_fork) - 1:.2e} (relative)",
    ])
    d_nine = math.log(1 / 0.9)
    d_one = 2 * math.pi * math.sqrt(1.01**2 - 1)
    d_fast = math.log(first) / 8
    write_output(__file__, "x_exercises", [
        f"1: 80 to 5 mm in {oscillations_until(5, first, ratio):.1f} oscillations",
        f"2: 160 to 1 mm in {oscillations_until(1, 2 * first, ratio):.1f} oscillations",
        f"3: ratio 0.9: delta = {d_nine:.4f}; half in {math.log(2) / d_nine:.2f}",
        f"4: F = 0.08 N: loss {4000 * 0.08 / k:.1f} mm per oscillation;"
        f" {first / (4000 * 0.08 / k):.0f} oscillations",
        f"5: period 1 % longer: delta = {d_one:.3f}; ratio {math.exp(-d_one):.3f}",
        f"6: 1 mm in 8 oscillations: delta = {d_fast:.4f}; time"
        f" {8 * t0 * period_factor(d_fast):.2f} s;"
        f" c = {damping_coefficient(m, k, d_fast):.3f} kg/s",
    ])

    gamma, wd = c / 2 / m, 2 * math.pi / period
    write_csv("ch02-motion.csv", ("t", "x", "env"), [
        (t, first * math.exp(-gamma * t) * (math.cos(wd * t) + gamma / wd * math.sin(wd * t)),
         first * math.exp(-gamma * t))
        for t in (i * 0.02 for i in range(int(32 * period / 0.02) + 1))])
    write_csv("ch02-peaks.csv", ("n", "viscous", "dry"), [
        (n, amplitude(n, first, ratio), rubbing[n][1] if n < len(rubbing) else 0)
        for n in range(41)])
    write_csv("ch02-period.csv", ("nhalf", "percent"), [
        (n, 100 * (period_factor(math.log(2) / n) - 1))
        for n in (0.5 * 1.08**i for i in range(48))])

    today = "2026-12-23"
    publish("ch02", {
        "amplitude_ratio_per_oscillation": {
            "value": round(ratio, 6), "unit": "", "tag": "computed", "retrieved": today,
            "note": "viscous damping only; amplitude halves in 10 oscillations (A-001)",
            "source": "companion/ch02/damping.py"},
        "period_damped": {
            "value": round(period, 6), "unit": "s", "tag": "computed", "retrieved": today,
            "note": "mass 1 kg, stiffness 40 N/m (A-001), massless spring",
            "source": "companion/ch02/damping.py"},
    })


if __name__ == "__main__":
    main()
