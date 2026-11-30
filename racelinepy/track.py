import numpy as np
from numpy.typing import NDArray
from pathlib import Path
from racelinepy import geometry

class Track:
    """Represents a closed racetrack using a reference centerline
    and lateral track widths.

    Attributes:
        name: Name of the racetrack.
        centerline: Reference coordinates in meters, shape (N, 2).
        width_left: Distance to the left boundary in meters, shape (N,).
        width_right: Distance to the right boundary in meters, shape (N,).
    """
    def __init__(self, 
                 name: str, 
                 centerline: NDArray[np.float64], 
                 width_left: NDArray[np.float64], 
                 width_right: NDArray[np.float64]
                 ):
        
        self.name = name
        self.centerline = centerline
        self.width_left = width_left
        self.width_right = width_right


    @classmethod
    def from_csv(cls, file: str, name: str | None = None) -> "Track":
        """Load a racetrack from a TUM Racetrack Database CSV file.

        Args:
            file: Path to the CSV file.
            name: Optional track name. Defaults to the filename
                without its extension.

        Returns:
            Track: Racetrack instance containing the loaded geometry.
        """

        if name is None:
            name = Path(file).stem

        track_data = np.loadtxt(fname=file, dtype=np.float64, delimiter=",", comments="#")

        # TUM CSV column order: x, y, right width, left width.
        centerline = track_data[:,:2]
        width_right = track_data[:, 2]
        width_left = track_data[:, 3]

        return cls(name, centerline, width_left, width_right)


    
    def compute_tangents(self) -> NDArray[np.float64]:
        """Compute unit tangent vectors along the track centerline.

        Returns:
            NDArray[np.float64]: Unit tangent vectors of shape (N, 2),
                pointing in the direction of increasing track index.
        """

        return geometry.compute_tangents(self.centerline)


    def compute_normals(self) -> NDArray[np.float64]:
        """Compute left-pointing unit normals along the track centerline.

        Returns:
            NDArray[np.float64]: Unit normal vectors of shape (N, 2),
                pointing towards the left track boundary.
        """

        return geometry.compute_normals(self.centerline)


    def compute_segment_lengths(self) -> NDArray[np.float64]:
        """Compute the distances between consecutive centerline points.

        Includes the closing segment from the last point to the first.

        Returns:
            NDArray[np.float64]: Segment lengths in meters, shape (N,).
        """

        return geometry.compute_segment_lengths(self.centerline)


    def compute_arc_length(self) -> NDArray[np.float64]:
        """Compute the cumulative arc length along the track centerline.

        The first centerline point defines the origin (s = 0).

        Returns:
            NDArray[np.float64]: Cumulative distances in meters,
                shape (N,).
        """

        return geometry.compute_arc_length(self.centerline)


    def compute_track_length(self) -> float:
        """Compute the total length of the closed track centerline.

        Returns:
            float: Total track length in meters.
        """

        return geometry.compute_length(self.centerline)


    def compute_curvature(self) -> NDArray[np.float64]:
        """Compute the signed curvature along the track centerline.

        Positive curvature indicates a left turn, while negative
        curvature indicates a right turn.

        Returns:
            NDArray[np.float64]: Signed curvature in inverse meters
                (1/m), shape (N,).
        """

        return geometry.compute_curvature(self.centerline)


    def compute_boundaries(self) -> tuple[NDArray[np.float64], NDArray[np.float64]]:
        """Compute the left and right track boundaries.

        Offsets each centerline point along its unit normal vector
        by the corresponding lateral track width.

        Returns:
            tuple[NDArray[np.float64], NDArray[np.float64]]:
                Left and right boundary coordinates in meters,
                each of shape (N, 2).
        """

        # Reshape track widths to (N, 1) for row-wise broadcasting.
        width_l = self.width_left[:, None]
        width_r = self.width_right[:, None]

        # Offset the centerline along the left-pointing unit normals.
        normals = self.compute_normals()

        boundary_left = self.centerline + normals * width_l
        boundary_right = self.centerline - normals * width_r

        return boundary_left, boundary_right
