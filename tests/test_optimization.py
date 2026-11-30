
import numpy as np

from racelinepy.racing_line import RacingLineParametrization
from tests.test_geometry import create_circle_track
from racelinepy.optimization import (
    minimum_curvature_objective,
    track_boundary_constraints
)


def test_circle_objective():
    """Validate the curvature objective against an analytical circle."""

    radius = 100.0
    track = create_circle_track(radius, 1000)
    parametrization = RacingLineParametrization(track, 20)

    control_offsets = np.zeros(20)

    expected_cost = 2 * np.pi / radius
    actual_cost = minimum_curvature_objective(
        control_offsets, parametrization
    )

    relative_error = abs(actual_cost - expected_cost) / expected_cost

    print(f"Reference cost: {expected_cost:.10f} 1/m")
    print(f"Numerical cost: {actual_cost:.10f} 1/m")
    print(f"Relative error: {relative_error * 100:.6f}%")

    assert np.isclose(actual_cost, expected_cost, rtol=1e-4)


def test_constant_offset_objective():
    """Validate the objective for a constant lateral offset."""

    radius = 100.0
    offset = 3.0

    track = create_circle_track(radius, 1000)
    parametrization = RacingLineParametrization(track, 20)

    control_offsets = np.full(20, offset)

    # Positive offsets point inward on a counterclockwise circle.
    expected_radius = radius - offset
    expected_cost = 2 * np.pi / expected_radius

    actual_cost = minimum_curvature_objective(
        control_offsets, parametrization
    )

    assert np.isclose(actual_cost, expected_cost, rtol=1e-4)


def test_objective_behavior():
    """Verify that larger circular trajectories have lower costs."""

    track = create_circle_track(100.0, 1000)
    parametrization = RacingLineParametrization(track, 20)

    inner_cost = minimum_curvature_objective(
        np.full(20, 3.0), parametrization
    )

    center_cost = minimum_curvature_objective(
        np.zeros(20), parametrization
    )

    outer_cost = minimum_curvature_objective(
        np.full(20, -3.0), parametrization
    )

    assert outer_cost < center_cost < inner_cost

def test_constraint_shape():
    """Verify the dimensions of the constraint vector."""

    track = create_circle_track(100.0, 1000)
    parametrization = RacingLineParametrization(track, 20)

    constraints = track_boundary_constraints(
        np.zeros(20), parametrization
    )

    assert constraints.shape == (2000,)


def test_constraint_values():
    """Validate the numerical clearance to both boundaries."""

    track = create_circle_track(100.0, 1000)
    parametrization = RacingLineParametrization(track, 20)

    constraints = track_boundary_constraints(
        np.full(20, 3.0), parametrization, margin=0.5
    )

    # Track widths are 5 m on both sides.
    assert np.allclose(constraints[:1000], 1.5)
    assert np.allclose(constraints[1000:], 7.5)


def test_constraint_feasibility():
    """Verify agreement with the racing line feasibility check."""

    track = create_circle_track(100.0, 1000)
    parametrization = RacingLineParametrization(track, 20)

    margin = 0.5

    for offset in [-6.0, -4.5, -3.0, 0.0, 3.0, 4.5, 6.0]:
        control_offsets = np.full(20, offset)

        racing_line = parametrization.create_racing_line(
            control_offsets
        )

        constraints = track_boundary_constraints(
            control_offsets, parametrization, margin
        )

        assert bool(np.all(constraints >= 0)) == (
            racing_line.is_feasible(margin)
        )


def test_negative_margin():
    """Verify that negative safety margins are rejected."""

    track = create_circle_track(100.0, 1000)
    parametrization = RacingLineParametrization(track, 20)

    try:
        track_boundary_constraints(
            np.zeros(20), parametrization, margin=-1.0
        )
    except ValueError:
        return

    raise AssertionError("Negative safety margin was accepted.")    


if __name__ == "__main__":
    test_circle_objective()
    print("[PASS] Analytical circle objective")

    test_constant_offset_objective()
    print("[PASS] Constant offset objective")

    test_objective_behavior()
    print("[PASS] Objective behavior")

    test_constraint_shape()
    print("[PASS] Constraint shape")

    test_constraint_values()
    print("[PASS] Constraint values")

    test_constraint_feasibility()
    print("[PASS] Constraint feasibility")

    test_negative_margin()
    print("[PASS] Negative margin validation")

    print("\nAll optimization tests passed.")
