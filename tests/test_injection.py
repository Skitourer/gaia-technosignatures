"""Tests of swarm injection and detection efficiency, on fictitious light curves only."""

from pathlib import Path
from typing import Any

import numpy as np
import pytest
from astropy.table import Table

from dyson_swarm_search import archive, cli, injection
from dyson_swarm_search.injection import (
    MomentCheck,
    Swarm,
    crossing_time_day,
    detection_efficiency,
    elements_in_front,
    expected_mean_transmission,
    expected_relative_variance,
    hidden_fraction,
    inject,
    seed_difference,
    transmission_moment_checks,
)
from dyson_swarm_search.variability import (
    LightCurve,
    VariabilityScore,
    dimming_asymmetry,
    dip_color_slope,
    dip_fraction,
    normalized_excess_variance,
)
from tests.conftest import make_epoch_table, make_light_curve, star_rows

ALPHA = 0.3  # large enough for 40 fictitious curves to allow detections


def quick_score(curve: LightCurve) -> VariabilityScore:
    """Score without the periodogram (about 0.3 s per curve) to keep tests fast."""
    return VariabilityScore(
        excess_variance=normalized_excess_variance(curve.g_flux, curve.g_flux_error),
        dimming_asymmetry=dimming_asymmetry(curve.g_flux),
        dip_fraction=dip_fraction(curve.g_flux),
        dip_color_slope=dip_color_slope(curve.bp_flux, curve.rp_flux),
        periodicity_power=float("nan"),
    )


def test_crossing_time_of_an_m_dwarf_swarm() -> None:
    # 0.3 solar radius and mass, orbit at 0.1 au: about 52 km/s, so 0.46 million km take
    # roughly 2.5 hours.
    assert crossing_time_day(0.3, 0.3, 0.1, 0.01) == pytest.approx(0.103, rel=0.01)
    with pytest.raises(ValueError, match="positive"):
        crossing_time_day(0.3, 0.3, 0.0, 0.01)


def test_counts_are_poisson_and_correlated_within_a_crossing(
    rng: np.random.Generator,
) -> None:
    swarm = Swarm(covering_fraction=0.05, element_area_ratio=0.01, crossing_time_day=0.1)
    spread = np.arange(20_000, dtype=np.float64)  # one day apart: independent
    counts = elements_in_front(spread, swarm, rng)
    assert counts.mean() == pytest.approx(5.0, rel=0.03)
    assert counts.var() == pytest.approx(5.0, rel=0.05)
    close = np.repeat(spread[:2000], 2) + np.tile([0.0, 0.001], 2000)  # 1 % of a crossing
    paired = elements_in_front(close, swarm, rng).reshape(-1, 2)
    assert np.corrcoef(paired[:, 0], paired[:, 1])[0, 1] > 0.9


def test_mean_hidden_fraction_matches_the_covering_fraction(rng: np.random.Generator) -> None:
    swarm = Swarm(covering_fraction=0.1, element_area_ratio=1e-4, crossing_time_day=0.1)
    counts = elements_in_front(np.arange(5000, dtype=np.float64), swarm, rng)
    hidden = hidden_fraction(counts, swarm.element_area_ratio)
    assert hidden.mean() == pytest.approx(1 - np.exp(-0.1), rel=0.01)
    assert hidden.std() < 0.005  # many small elements: steady dimming
    assert list(hidden_fraction(np.array([0, 1, 3]), 2.0)) == [0.0, 1.0, 1.0]


def test_injection_is_grey(rng: np.random.Generator) -> None:
    curve = make_light_curve(rng)
    swarm = Swarm(covering_fraction=0.2, element_area_ratio=0.5, crossing_time_day=0.1)
    injected = inject(curve, swarm, rng)
    np.testing.assert_allclose(injected.bp_flux / curve.bp_flux, injected.rp_flux / curve.rp_flux)
    np.testing.assert_allclose(injected.g_flux / curve.g_flux, injected.rp_flux / curve.rp_flux)
    assert np.all(injected.g_flux <= curve.g_flux)


def test_efficiency_separates_rare_large_elements_from_many_small_ones() -> None:
    rng = np.random.default_rng(seed=7)
    curves = [make_light_curve(rng) for _ in range(40)]
    nothing = Swarm(0.0, 0.01, 0.1)
    large = Swarm(0.05, 1.0, 0.1)
    small = Swarm(0.05, 1e-6, 0.1)
    assert detection_efficiency(curves, nothing, rng, ALPHA, quick_score) <= ALPHA + 0.1
    assert detection_efficiency(curves, large, rng, ALPHA, quick_score) >= 0.9
    assert detection_efficiency(curves, small, rng, ALPHA, quick_score) <= ALPHA + 0.1


def test_efficiency_is_stable_when_the_seed_changes() -> None:
    curves = [make_light_curve(np.random.default_rng(seed)) for seed in range(40)]
    swarm = Swarm(0.02, 0.3, 0.1)
    efficiencies = [
        detection_efficiency(curves, swarm, np.random.default_rng(seed), ALPHA, quick_score)
        for seed in (1, 2)
    ]
    assert abs(efficiencies[0] - efficiencies[1]) <= 0.15


def test_invalid_inputs_are_rejected(rng: np.random.Generator) -> None:
    with pytest.raises(ValueError, match="covering_fraction"):
        Swarm(1.0, 0.1, 0.1)
    with pytest.raises(ValueError, match="positive"):
        Swarm(0.1, 0.0, 0.1)
    with pytest.raises(ValueError, match="needs at least"):
        detection_efficiency(
            [make_light_curve(rng)] * 5, Swarm(0.1, 0.1, 0.1), rng, ALPHA, quick_score
        )


def fake_injection_archive(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, rng: np.random.Generator
) -> list[str]:
    """Serve fictitious candidate D and 15 control stars; return a quick command."""

    def fake_run(adql: str) -> Table:
        ids = [2660349163149053824] if "IN (" in adql else list(range(100, 115))
        return star_rows(ids, rng)

    def fake_fetch(source_ids: list[int], data_release: str) -> dict[int, Table]:
        return {source_id: make_epoch_table(source_id, rng) for source_id in source_ids}

    def quick_efficiency(*arguments: Any, **options: Any) -> float:
        options.pop("reference")
        return detection_efficiency(*arguments, score=quick_score, **options)

    monkeypatch.setenv("DSS_DATA_DIR", str(tmp_path))
    monkeypatch.setattr(archive, "run_gaia_query", fake_run)
    monkeypatch.setattr(archive, "fetch_gaia_epoch_photometry", fake_fetch)
    monkeypatch.setattr(cli, "detection_efficiency", quick_efficiency)
    monkeypatch.setattr(cli, "score_light_curve", quick_score)
    return ["injection-recovery", "D", "--alpha", "0.5", "--size", "14"]


def test_cli_prints_an_efficiency_grid(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    rng: np.random.Generator,
) -> None:
    command = fake_injection_archive(tmp_path, monkeypatch, rng)
    exit_code = cli.main([*command, "--workers", "1"])
    captured = capsys.readouterr()
    # 14 uninjected curves, then 14 per grid cell for two seeds: 14 * (1 + 2 * 36).
    assert "D: light curves scored: 1022/1022 (100 %)" in captured.err
    output = captured.out.splitlines()
    saved = [Path(line.removeprefix("Results saved to ")) for line in output[-3:]]
    lines = output[:-3]
    assert lines[0] == "14 control light curves of candidate D"
    assert len(lines) == 2 + 6 + 3
    assert len(lines[7].replace("*", "").split()) == 7
    assert lines[9].startswith(("PASS  seeds 20261202 and 20261203", "FAIL  seeds"))
    # 14 stars are too few for the rarest dips (no occulted epoch), so either outcome.
    assert lines[10].startswith(("PASS  injected transmission", "FAIL  injected transmission"))
    assert "/144 checks" in lines[10]
    assert exit_code == (0 if lines[9].startswith("PASS") and lines[10].startswith("PASS") else 1)
    grid_rows = saved[0].read_text(encoding="utf-8").splitlines()
    assert grid_rows[0].startswith("label,seed,covering_fraction,element_area_ratio,efficiency")
    assert len(grid_rows) == 1 + 2 * 6 * 6
    moment_rows = saved[1].read_text(encoding="utf-8").splitlines()
    assert moment_rows[0].startswith(
        "label,seed,covering_fraction,element_area_ratio,quantity,measured,expected,"
        "standard_error,outcome"
    )
    assert len(moment_rows) == 1 + 2 * 6 * 6 * 2
    criteria_rows = saved[2].read_text(encoding="utf-8").splitlines()
    assert [row.split(",")[1] for row in criteria_rows[1:]] == [
        "seed_difference",
        "injection_moments",
    ]
    # Injections are drawn before scoring, so a process pool gives the same grid.
    assert cli.main([*command, "--workers", "2"]) == exit_code
    assert capsys.readouterr().out.splitlines()[:-3] == lines


def test_the_moment_criterion_sets_the_exit_code(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    rng: np.random.Generator,
) -> None:
    command = fake_injection_archive(tmp_path, monkeypatch, rng)
    monkeypatch.setattr(cli, "seed_difference", lambda *grids: 0.0)  # pyright: ignore[reportUnknownLambdaType]
    passing = MomentCheck("mean_transmission", 1.0, 1.0, 0.01)
    failing = MomentCheck("relative_variance", 2.0, 1.0, 0.01)
    monkeypatch.setattr(cli, "transmission_moment_checks", lambda *_: (passing, passing))  # pyright: ignore[reportUnknownLambdaType]
    assert cli.main([*command, "--workers", "1"]) == 0
    assert "PASS  injected transmission matches its model in 144/144" in capsys.readouterr().out
    monkeypatch.setattr(cli, "transmission_moment_checks", lambda *_: (passing, failing))  # pyright: ignore[reportUnknownLambdaType]
    # A failed pass criterion stops the analysis (pre-registration), like negative-control.
    assert cli.main([*command, "--workers", "1"]) == 1
    assert "FAIL  injected transmission matches its model in 72/144" in capsys.readouterr().out


def test_seed_criterion_measures_the_largest_difference() -> None:
    grid = [[0.0, 0.1], [0.5, 0.9], [0.48, 1.0]]
    assert seed_difference(grid, [[0.0, 0.1], [0.53, 0.9], [0.48, 0.99]]) == pytest.approx(0.03)


def test_expected_moments_are_those_of_the_poisson_model() -> None:
    # Transmission (1 - a)^N with N Poisson of mean gamma / a: E[T] = exp(-gamma) and
    # Var(T) / E[T]^2 = exp(gamma * a) - 1, with a capped at the whole disc.
    swarm = Swarm(covering_fraction=0.1, element_area_ratio=0.2, crossing_time_day=0.1)
    assert expected_mean_transmission(swarm) == pytest.approx(np.exp(-0.1))
    assert expected_relative_variance(swarm) == pytest.approx(np.expm1(0.02))
    capped = Swarm(covering_fraction=0.1, element_area_ratio=10.0, crossing_time_day=0.1)
    assert expected_relative_variance(capped) == pytest.approx(np.expm1(0.1))


def gaia_like_times(rng: np.random.Generator) -> np.ndarray:
    """Return fictitious transit times: about 40, in pairs 106.5 minutes apart."""
    starts = np.sort(rng.uniform(0, 2000, 20))
    return np.sort(np.concatenate([starts, starts + 106.5 / 1440]))


@pytest.mark.parametrize(("covering_fraction", "element_area_ratio"), [(0.3, 0.1), (0.03, 10.0)])
def test_the_injection_matches_its_analytic_moments(
    covering_fraction: float, element_area_ratio: float
) -> None:
    rng = np.random.default_rng(seed=20261220)
    times = [gaia_like_times(rng) for _ in range(500)]
    crossing = crossing_time_day(0.3, 0.3, 0.1, element_area_ratio)
    swarm = Swarm(covering_fraction, element_area_ratio, crossing)
    checks = transmission_moment_checks(times, swarm, rng)
    assert [check.quantity for check in checks] == ["mean_transmission", "relative_variance"]
    assert all(check.passed for check in checks)


def test_a_wrong_injection_fails_the_moment_check(monkeypatch: pytest.MonkeyPatch) -> None:
    rng = np.random.default_rng(seed=20261220)
    times = [gaia_like_times(rng) for _ in range(500)]
    swarm = Swarm(0.1, 0.1, crossing_time_day(0.3, 0.3, 0.1, 0.1))
    # Elements drawn at half the right rate: the mean dimming is wrong.
    real_elements_in_front = injection.elements_in_front
    halved = Swarm(0.05, 0.1, swarm.crossing_time_day)
    monkeypatch.setattr(
        injection,
        "elements_in_front",
        lambda times_day, _swarm, generator: real_elements_in_front(times_day, halved, generator),  # pyright: ignore[reportUnknownLambdaType, reportUnknownArgumentType]
    )
    assert not all(check.passed for check in transmission_moment_checks(times, swarm, rng))


def test_moment_tolerance_adds_five_percent_and_four_standard_errors() -> None:
    inside = MomentCheck("relative_variance", 1.08, 1.0, 0.01)
    outside = MomentCheck("relative_variance", 1.0901, 1.0, 0.01)
    assert inside.passed
    assert inside.deviation_ratio == pytest.approx(0.08 / 0.09)
    assert not outside.passed
    assert MomentCheck("mean_transmission", 1.0, 1.0, 0.0).deviation_ratio == 0.0
    with pytest.raises(ValueError, match="at least two"):
        transmission_moment_checks(
            [np.arange(10.0)], Swarm(0.1, 0.1, 0.1), np.random.default_rng(1)
        )
