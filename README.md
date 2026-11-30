
# RaceLinePy

**An open-source Python toolkit for racing line optimization,
track geometry analysis and simracing telemetry.**

RaceLinePy is a personal engineering project exploring the
mathematical and computational methods behind racing line
optimization, vehicle dynamics and motorsport telemetry analysis.

The project is being developed incrementally, with an emphasis
on numerical accuracy, mathematical validation and a modular
Python architecture.

> **Development status:** Active development.
> Track geometry, curvature analysis, periodic Frenet-based
> racing line parametrization and constrained minimum curvature
> optimization are implemented.
> Initial optimization on Spa-Francorchamps has been successful.
> Optimization validation and benchmarking is the next milestone.

## Features

### Track Geometry

- Import tracks from the TUM Racetrack Database
- Compute unit tangent and normal vectors
- Reconstruct left and right track boundaries
- Compute segment lengths, cumulative arc length and track length
- Handle closed tracks using periodic indexing

### Curvature Analysis

- Compute signed curvature using periodic central differences
- Visualize curvature profiles along the track
- Display absolute curvature using an interactive color overlay
- Validate numerical curvature against analytical solutions
- Verify second-order convergence on circular test tracks

### Racing Line Representation

- Represent racing lines using lateral Frenet offsets
- Transform Frenet coordinates into Cartesian coordinates
- Distribute control points uniformly along the reference arc length
- Reduce optimization dimensionality through control point parametrization
- Generate smooth offset fields using periodic cubic spline interpolation
- Validate discrete lateral track constraints with configurable safety margins
- Validate transformations and interpolation against analytical reference geometry

### Minimum Curvature Optimization

- Minimize integrated squared curvature along the racing line
- Evaluate curvature costs using periodic trapezoidal integration
- Solve constrained nonlinear optimization problems using SciPy SLSQP
- Enforce lateral track boundary constraints at all sampling points
- Support configurable safety margins and numerical feasibility tolerances
- Initialize optimization from the reference centerline
- Provide convergence diagnostics and objective value comparisons
- Reuse generalized geometry functions for arbitrary closed planar curves

### Visualization

- Interactive track viewer
- Track boundaries and driving surface
- Toggleable curvature color map
- Signed curvature profile
- Racing line overlay
- Toggleable control point visualization
- Independent visibility controls for trajectory overlays
- Consistent dark-mode visualization theme
- Comparative curvature profiles of centerline and optimized racing line

### Racing Line and Interpolation Validation

The Frenet transformation and periodic spline interpolation
have been validated using synthetic circular tracks and
analytical reference functions.

| Metric | Result |
|---|---:|
| Reference track points | 1000 |
| Control points | 20 |
| Reference function | Periodic sine wave |
| Offset amplitude | 3 m |
| Maximum interpolation error | 7.703376e-05 m |
| Maximum interpolation error | 0.077 mm |
| Racing line tests | 11/11 passed |

The validation suite covers:

- Zero-offset identity transformation
- Left and right boundary reconstruction
- Analytical radius validation
- Zero and constant offset interpolation
- Control point reproduction
- Periodic interpolation accuracy
- Lateral constraint validation
- Safety margin validation
- Local constraint violation detection

## Minimum Curvature Optimization Results

### Spa-Francorchamps

The first successful optimization was performed on
Spa-Francorchamps using 100 independent control point offsets
and periodic cubic spline interpolation.

The objective minimizes the integrated squared curvature
along the resulting racing line:

$$
J(\mathbf{u}) =
\int_0^{L(\mathbf{u})} \kappa(s;\mathbf{u})^2\,ds
$$

The optimization is subject to lateral track boundary
constraints at all discrete reference track points.

| Metric | Result |
|---|---:|
| Reference track points | 1401 |
| Control points | 100 |
| Inequality constraints | 2802 |
| Safety margin | 0.5 m |
| Optimization method | SLSQP |
| Initial curvature cost | 0.63365939 1/m |
| Optimized curvature cost | 0.52061126 1/m |
| **Curvature cost reduction** | **17.84%** |
| Solver iterations | 161 |
| Objective evaluations | 16261 |
| Maximum constraint violation | 6.99e-09 m |
| Solver convergence | Successful |
| Numerical feasibility | Within 1 µm tolerance |

The result demonstrates successful constrained geometric
optimization of a real-world racetrack.

The current objective considers geometric curvature only.
Vehicle dynamics, acceleration and braking constraints,
velocity profiles and lap time optimization will be introduced
in subsequent development phases.

The solution is not guaranteed to be globally optimal.
Continuous track boundary feasibility between sampling points
has not yet been established.

## Project Structure

```text
RaceLinePy/
├── data/
│   └── tracks/
├── racelinepy/
│   ├── __init__.py
│   ├── geometry.py
│   ├── track.py
│   ├── racing_line.py
│   ├── optimization.py
│   └── visualization.py
├── tests/
│   ├── __init__.py
│   ├── test_geometry.py
│   ├── test_racing_line.py
│   └── test_optimization.py
├── .gitignore
├── LICENSE
├── main.py
├── requirements.txt
└── README.md
```

## Installation

Clone the repository:

```bash
git clone https://github.com/dinav05/RaceLinePy.git
cd RaceLinePy
```

Create and activate a virtual environment:

```bash
python -m venv .venv
source .venv/bin/activate
```

Install the dependencies:

```bash
pip install -r requirements.txt
```

The current visualization implementation uses the TkAgg
Matplotlib backend. Tkinter must be available on the system.

## Track Data

RaceLinePy currently uses track data from the
[TUM Racetrack Database](https://github.com/TUMFTM/racetrack-database).

Download the desired track CSV files and place them in:

```text
data/tracks/
```

The default example uses `Spa.csv`.

## Usage

Run the example application:

```bash
python main.py
```

### Track Analysis

```python
from racelinepy.track import Track

track = Track.from_csv("data/tracks/Spa.csv")

length = track.compute_track_length()
curvature = track.compute_curvature()
left, right = track.compute_boundaries()

print(f"Track length: {length:.2f} m")
```


### Racing Line Parametrization

Generate a smooth, periodic racing line using a reduced number
of independent control point offsets.

```python
import numpy as np

from racelinepy.track import Track
from racelinepy.racing_line import RacingLineParametrization
from racelinepy.visualization import plot_track

import matplotlib.pyplot as plt

track = Track.from_csv("data/tracks/Spa.csv")

n_control_points = 100

parametrization = RacingLineParametrization(
    track, n_control_points
)

control_offsets = 3.0 * np.sin(
    np.linspace(
        0, 20 * np.pi,
        n_control_points,
        endpoint=False
    )
)

racing_line = parametrization.create_racing_line(control_offsets)

print(racing_line.is_feasible(margin=0.5))

plot_track(
    track,
    racing_line,
    parametrization,
    control_offsets
)

plt.show()
```

This example generates an artificial periodic trajectory for
visualization and validation purposes.

The lateral constraints are currently evaluated at the discrete
reference track points. Continuous feasibility between sampling
points is not guaranteed.

The trajectory is not yet optimized for curvature or lap time.


### Minimum Curvature Optimization

Compute a minimum curvature racing line subject to lateral
track boundary constraints.

```python
from racelinepy.track import Track
from racelinepy.racing_line import RacingLineParametrization
from racelinepy.optimization import optimize_minimum_curvature
from racelinepy.visualization import plot_track, plot_curvature

import matplotlib.pyplot as plt

track = Track.from_csv("data/tracks/Spa.csv")

parametrization = RacingLineParametrization(track, 100)

result = optimize_minimum_curvature(
    parametrization,
    margin=0.5,
    max_iterations=500,
    tolerance=1e-6
)

if not result.success:
    raise RuntimeError(result.message)

control_offsets = result.x
racing_line = parametrization.create_racing_line(control_offsets)

print(f"Curvature cost: {result.fun:.8f} 1/m")
print(f"Iterations: {result.nit}")
print(racing_line.is_feasible(margin=0.5, tolerance=1e-6))

plot_track(track, racing_line, parametrization, control_offsets)
plot_curvature(track, racing_line)

plt.show()
```



## Testing

Run the geometry, racing line and optimization validation tests:

```bash
python -m tests.test_geometry
python -m tests.test_racing_line
python -m tests.test_optimization
```

The validation suite includes analytical geometry validation,
numerical convergence analysis, periodic interpolation tests,
curvature objective validation and track boundary constraint tests.


## Roadmap

### Phase 1 — Minimum Curvature Racing Line

- [x] M1 — Track Loader
- [x] M2 — Track Geometry
- [x] M3 — Curvature Analysis
- [x] M4 — Racing Line Parametrization
  - [x] Lateral Frenet offset transformation
  - [x] Control point selection
  - [x] Periodic interpolation
  - [x] Track constraint validation
  - [x] Racing line visualization
- [x] M5 — Minimum Curvature Optimization
  - [x] Generalized geometry functions
  - [x] Minimum curvature objective function
  - [x] Track boundary inequality constraints
  - [x] SciPy SLSQP optimizer
  - [x] First optimized racing line
  - [x] Comparative curvature visualization
- [ ] M6 — Optimization Validation and Benchmarking
  - [ ] Analytical optimizer validation
  - [ ] Control point resolution study
  - [ ] Multi-track benchmarking
  - [ ] Computational performance analysis
  - [ ] Numerical robustness and limitations

### Phase 2 — Vehicle Dynamics & Lap Time

- [ ] M7 — Vehicle Model
- [ ] M8 — Velocity Profile
- [ ] M9 — Lap Time Estimation
- [ ] M10 — Minimum Lap Time Optimization

### Phase 3 — Telemetry Analysis

- [ ] M11 — Simracing Telemetry Import
- [ ] M12 — Track Coordinate Alignment
- [ ] M13 — Driving and Performance Analysis
- [ ] M14 — Live Telemetry (optional)

## Technologies

- Python
- NumPy
- SciPy
- Matplotlib

## Acknowledgements

Track data is provided by the
[TUM Racetrack Database](https://github.com/TUMFTM/racetrack-database),
developed by the Institute of Automotive Technology at the
Technical University of Munich.

## Disclaimer

RaceLinePy is an experimental engineering and educational
project intended for numerical research and simracing analysis.
It is not intended for safety-critical vehicle control.

## License

RaceLinePy is licensed under the [MIT License](LICENSE).

Third-party track datasets are subject to their respective licenses.
