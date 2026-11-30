import numpy as np
from numpy.typing import NDArray
from racelinepy.racing_line import RacingLineParametrization
from racelinepy import geometry
from scipy.optimize import minimize, OptimizeResult

def minimum_curvature_objective(
    control_offsets: NDArray[np.float64],
    parametrization: RacingLineParametrization
) -> float:
    """Evaluate the integrated squared curvature of a racing line.

    Constructs a racing line from the given control offsets and
    approximates the integral of squared curvature with respect to
    arc length using the periodic trapezoidal rule.

    Args:
        control_offsets: Lateral control point offsets in meters,
            shape (M,).
        parametrization: Racing line parametrization defining the
            control point locations and interpolation.

    Returns:
        float: Integrated squared curvature cost in inverse meters
            (1/m). Lower values indicate a lower curvature cost.
    """

    # Construct the racing line and obtain Cartesian coordinates.
    racing_line = parametrization.create_racing_line(control_offsets)
    points = racing_line.to_cartesian()

    # Compute the geometric properties of the racing line.
    curvature = geometry.compute_curvature(points)
    segment_lengths = geometry.compute_segment_lengths(points)

    # Square the curvature to penalize both turning directions equally.
    squared_curvature = curvature**2

    # Apply the periodic trapezoidal rule to each segment.
    segment_costs = (
        0.5
        * (squared_curvature + np.roll(squared_curvature, shift=-1))
        * segment_lengths
    )

    # Sum all segment contributions to obtain the total objective value.
    return float(np.sum(segment_costs))


def track_boundary_constraints(
    control_offsets: NDArray[np.float64],
    parametrization: RacingLineParametrization,
    margin: float = 0.0
) -> NDArray[np.float64]:
    """Evaluate the track boundary inequality constraints.

    Computes the remaining lateral clearance to both track
    boundaries at every interpolated racing line point, taking
    the specified safety margin into account.

    All constraint values must be non-negative for the racing
    line to be feasible at the discrete sampling points.

    Args:
        control_offsets: Lateral control point offsets in meters,
            shape (M,).
        parametrization: Racing line parametrization defining the
            reference track and offset interpolation.
        margin: Minimum lateral clearance from each track
            boundary in meters. Must be non-negative.

    Returns:
        NDArray[np.float64]: Constraint values in meters,
            shape (2 * N,). The first N elements correspond to
            the left boundary and the remaining N elements to
            the right boundary.

    Raises:
        ValueError: If the safety margin is negative.
    """

    if margin < 0:
        raise ValueError("Safety margin must be non-negative.")

    # Interpolate control offsets at all reference track points.
    interpolated_offsets = parametrization.interpolate_offsets(
        control_offsets
    )

    # Obtain the lateral track widths.
    width_left = parametrization.track.width_left
    width_right = parametrization.track.width_right

    # Compute the remaining clearance to each safety boundary.
    g_left = width_left - margin - interpolated_offsets
    g_right = width_right - margin + interpolated_offsets

    # Combine all inequality constraints into a single vector.
    return np.concatenate((g_left, g_right))

def optimize_minimum_curvature(
    parametrization: RacingLineParametrization,
    margin: float = 0.0,
    max_iterations: int = 100,
    tolerance: float = 1e-6
) -> OptimizeResult:
    """Optimize a racing line by minimizing its integrated squared curvature.

    Uses Sequential Least Squares Programming (SLSQP) to minimize
    the curvature objective while satisfying the lateral track
    boundary constraints at all discrete sampling points.

    The optimization starts from the reference track centerline
    using zero lateral control offsets.

    Args:
        parametrization: Racing line parametrization defining the
            reference track and optimization variables.
        margin: Minimum lateral clearance from each track
            boundary in meters.
        max_iterations: Maximum number of solver iterations.
        tolerance: SLSQP convergence tolerance (ftol).

    Returns:
        OptimizeResult: SciPy optimization result containing the
            optimized control offsets, final objective value,
            convergence status and solver diagnostics.
    """

    # Initialize all control offsets to zero (reference centerline).
    x0 = np.zeros(len(parametrization.control_s))

    # Solve the constrained nonlinear optimization problem.
    result: OptimizeResult = minimize(
        fun=minimum_curvature_objective,
        x0=x0,
        args=(parametrization,),
        method="SLSQP",
        constraints={
            "type": "ineq",
            "fun": track_boundary_constraints,
            "args": (parametrization, margin)
        },
        options={
            "maxiter": max_iterations,
            "ftol": tolerance,
            "disp": True
        }
    )

    return result