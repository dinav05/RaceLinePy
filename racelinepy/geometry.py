"""Numerical geometry utilities for closed planar curves.

All functions operate on ordered Cartesian coordinates of shape (N, 2)
and assume periodic connectivity between the last and first points.

The input curves must contain at least three distinct points, with
no duplicate endpoint or degenerate segments. Central difference
approximations assume approximately uniform spatial sampling.
"""

import numpy as np
from numpy.typing import NDArray


def compute_tangents(points: NDArray[np.float64]) -> NDArray[np.float64]:
    """Compute unit tangent vectors along a closed planar curve.

    Uses central differences with periodic indexing to approximate
    the local curve direction at each point.

    Args:
        points: Cartesian curve coordinates in meters, shape (N, 2).

    Returns:
        NDArray[np.float64]: Unit tangent vectors of shape (N, 2),
            pointing in the direction of increasing point index.
    """

    # Approximate tangent directions using periodic central differences.
    diff_vectors = (
        np.roll(points, shift=-1, axis=0)
        - np.roll(points, shift=1, axis=0)
    )

    # Preserve the second dimension to enable row-wise broadcasting.
    norms = np.linalg.norm(diff_vectors, axis=1, keepdims=True)

    # Normalize the tangent vectors to unit length.
    normed_vectors = diff_vectors / norms

    return normed_vectors


def compute_normals(points: NDArray[np.float64]) -> NDArray[np.float64]:
    """Compute left-pointing unit normal vectors along a closed curve.

    Rotates each unit tangent vector counterclockwise by 90 degrees.
    Normal vectors point to the left relative to the local direction
    of traversal.

    Args:
        points: Cartesian curve coordinates in meters, shape (N, 2).

    Returns:
        NDArray[np.float64]: Unit normal vectors of shape (N, 2).
    """

    tangents = compute_tangents(points)

    tangents_x = tangents[:, 0]
    tangents_y = tangents[:, 1]

    # Rotate each tangent vector by +90 degrees: (x, y) -> (-y, x).
    normals = np.column_stack([-tangents_y, tangents_x])

    return normals


def compute_segment_lengths(points: NDArray[np.float64]) -> NDArray[np.float64]:
    """Compute the Euclidean distances between consecutive curve points.

    Includes the closing segment from the last point to the first
    point using periodic indexing.

    Args:
        points: Cartesian curve coordinates in meters, shape (N, 2).

    Returns:
        NDArray[np.float64]: Segment lengths in meters, shape (N,).
            Element i represents the distance from point i to
            the next point.
    """

    # Compute forward displacement vectors with periodic indexing.
    forward_vectors = np.roll(points, shift=-1, axis=0) - points

    segment_lengths = np.linalg.norm(forward_vectors, axis=1)

    return segment_lengths


def compute_arc_length(points: NDArray[np.float64]) -> NDArray[np.float64]:
    """Compute the cumulative discrete arc length along a closed curve.

    The first point defines the origin (s = 0). The closing segment
    is excluded to maintain one arc length value per curve point.

    Args:
        points: Cartesian curve coordinates in meters, shape (N, 2).

    Returns:
        NDArray[np.float64]: Cumulative distances in meters, shape (N,).
    """

    # Exclude the closing segment and prepend the origin at s = 0.
    return np.insert(
        np.cumsum(compute_segment_lengths(points)[:-1]),
        0,
        0.0
    )


def compute_length(points: NDArray[np.float64]) -> float:
    """Compute the total discrete length of a closed planar curve.

    Includes all segments, including the closing segment from
    the last point to the first point.

    Args:
        points: Cartesian curve coordinates in meters, shape (N, 2).

    Returns:
        float: Total curve length in meters.
    """

    return float(np.sum(compute_segment_lengths(points)))


def compute_curvature(points: NDArray[np.float64]) -> NDArray[np.float64]:
    """Compute the signed curvature along a closed planar curve.

    Approximates the derivative of the unit tangent vectors with
    respect to arc length using periodic central differences.
    Projects the resulting derivative onto the unit normal vectors.

    Positive curvature indicates a left turn, while negative
    curvature indicates a right turn relative to the direction
    of traversal.

    Args:
        points: Cartesian curve coordinates in meters, shape (N, 2).

    Returns:
        NDArray[np.float64]: Signed curvature in inverse meters
            (1/m), shape (N,).
    """

    tangents = compute_tangents(points)

    # Compute the change in tangent direction using central differences.
    delta_tangents = (
        np.roll(tangents, shift=-1, axis=0)
        - np.roll(tangents, shift=1, axis=0)
    )

    segment_lengths = compute_segment_lengths(points)

    # Sum adjacent segment lengths to obtain the central difference interval.
    ds = (np.roll(segment_lengths, shift=1) + segment_lengths)[:, None]

    # Approximate the derivative of the unit tangents with respect to arc length.
    dtangent_ds = delta_tangents / ds

    normals = compute_normals(points)

    # Project the tangent derivative onto the left-pointing unit normals.
    curvature = np.sum(dtangent_ds * normals, axis=1)

    return curvature
