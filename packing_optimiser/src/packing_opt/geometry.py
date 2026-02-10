# packing_optimiser/src/packing_opt/geometry.py

"""
Geometry utilities for 3D box packing.

This module contains low-level spatial logic used by packing algorithms:
- Boundary checks (does a box fit inside the container?)
- Axis-aligned bounding box (AABB) overlap detection
- Placement feasibility checks

All geometry assumes:
- Axis-aligned boxes (no rotation beyond 90-degree axis swaps)
- Integer coordinates and dimensions
- A shared coordinate system with origin (0, 0, 0) at the container corner

This module is deliberately algorithm-agnostic.
It does not decide *where* to place boxes — only whether a placement is valid.
"""

from typing import Tuple
from packing_opt.models import Container, PlacedBox, Dimension3D, Position3D



AABB = Tuple[int, int, int, int, int, int] # (x0, x1, y0, y1, z0, z1) end-explusive



def is_within_continer(position: Position3D, dimensions: Dimension3D, container: Container) -> bool:
    """
    Check whether a box at a given position and size fits entirely
    within the container boundaries.
    """

    x, y, z = position
    length, width, height = dimensions

    return (x >= 0 and y >= 0 and z >= 0 and x + length <= container.length and y + width <= container.width and z + height <= container.height)

def make_aabb(position: Position3D, dimensions: Dimension3D) -> AABB:
    """
    Build an axis-aligned bounding box tuple (end-exclusive).
    """

    x, y, z = position
    length, width, height = dimensions

    return (x, x + length, y, y + width, z, z + height)

def aabb_overlap(box_a: PlacedBox, box_b: PlacedBox) -> bool:
    """
    Check whether two axis-aligned bounding boxes overlap.

    Touching faces or edges are NOT considered overlap.
    """

    ax0, ax1, ay0, ay1, az0, az1 = box_a.axis_aligned_bounding_box()
    bx0, bx1, by0, by1, bz0, bz1 = box_b.axis_aligned_bounding_box()

    return (ax0 < bx1 and ax1 > bx0 and ay0 < by1 and ay1 > by0 and az0 < bz1 and az1 > bz0)

def overlaps_any_aabb(candidate_aabb: AABB, placed_boxes: list[PlacedBox]) -> bool:
    """
    Check whether a candidate AABB overlaps with any already placed box.
    """

    for placed in placed_boxes:
        if aabb_overlap(candidate_aabb, placed.axis_aligned_bounding_box()):
            return True
    
    return False

def can_place_box(*, container: Container, position: Position3D, dimensions: Dimensions3D) -> bool:
    """
    Determine whether a box with given dimensions can be placed
    at the specified position inside the container.

    Conditions:
    - Must fit within container bounds
    - Must not overlap any existing placed boxes
    """

    if not is_within_continer(position, dimensions, container):
        return False
    
    candidate_aabb = make_aabb(position, dimensions)

    return not overlaps_any_aabb(candidate_aabb, container.placed_boxes)