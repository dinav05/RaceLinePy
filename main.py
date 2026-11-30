import numpy as np

from racelinepy.track import Track
from racelinepy.racing_line import RacingLineParametrization
from racelinepy.visualization import plot_track, plot_curvature
from racelinepy.optimization import (
    optimize_minimum_curvature,
    minimum_curvature_objective,
    track_boundary_constraints
)

import matplotlib.pyplot as plt


def main() -> None:
    track = Track.from_csv("data/tracks/Spa.csv")

    parametrization = RacingLineParametrization(track, 100)

    initial_cost = minimum_curvature_objective(
        np.zeros(100), parametrization
    )

    result = optimize_minimum_curvature(
        parametrization,
        margin=0.5,
        max_iterations=500,
        tolerance=1e-6
    )

    constraints = track_boundary_constraints(
        result.x, parametrization, margin=0.5
    )

    print(f"Minimum constraint: {np.min(constraints):.12e} m")
    print(f"Violated constraints: {np.sum(constraints < 0)}")
    print(f"Maximum violation: {max(0.0, -np.min(constraints)):.12e} m")

    control_offsets = result.x
    racing_line = parametrization.create_racing_line(control_offsets)

    print(f"Success:        {result.success}")
    print(f"Message:        {result.message}")
    print(f"Iterations:     {result.nit}")
    print(f"Evaluations:    {result.nfev}")
    print(f"Initial cost:   {initial_cost:.8f} 1/m")
    print(f"Optimized cost: {result.fun:.8f} 1/m")
    print(f"Cost reduction: {(1 - result.fun / initial_cost):.2%}")
    print(f"Feasible:       {racing_line.is_feasible(margin=0.5, tolerance=1e-6)}")

    plot_track(track, racing_line, parametrization, control_offsets)
    plot_curvature(track, racing_line)

    plt.show()


if __name__ == "__main__":
    main()