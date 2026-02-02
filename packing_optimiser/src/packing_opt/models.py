# src/packing_opt/models.py

from dataclasses import dataclass, field
from typing import Iterable, List, Optional, Sequence, Tuple
import random



Dimension3D = Tuple[int, int, int] # (length, width, height) dimensions
Position3D = Tuple[int, int, int] # (x, y, z) position



@dataclass(frozen=True, slots=True)
class Box:
    """
    A box before placement.
    Dimensions are integers (e.g., mm) to avoid float weirdness.
    """

    box_id: str
    length: int
    width: int
    height: int
    weight: float = 0.0

    def dims(self) -> Dimension3D:
        return (self.length, self.width, self.height)
    
    def volume(self) -> int:
        return (self.length, self.width, self.height)
    
    def orientations(self) -> List[Dimension3D]:
        """
        All 6 axis-aligned rotations (length, width, height).
        Deduplicated (so cubes don't return 6 identical orientations).
        """

        x, y, z = self.length, self.width, self.height
        candidates = [
            (x, y, z),
            (x, z, y),
            (y, x, z),
            (y, z, x),
            (z, x, y),
            (z, y, x)
        ]

        seen = set()
        orientations: List[Dimension3D] = []

        for dims in candidates:
            if dims not in seen:
                seen.add(dims)
                orientations.append(dims)
        
        return orientations
    
@dataclass(frozen=True, slots=True)
class PlacedBox:
    """
    A box with a chosen orientation and an (x, y, z) position in the container.
    """

    box: Box
    x: int
    y: int
    z: int
    length: int
    width: int
    height: int

    def pos(self) -> Position3D:
        return (self.x, self.y, self.z)
    
    def dims(self) -> Dimension3D:
        return (self.length, self.width, self.height)
    
    def volume(self) -> int:
        return self.length * self.width *self.height
    
    def axis_aligned_bounding_box(self) -> Tuple[int, int, int, int, int, int]:
        """
        Axis-aligned bounding box as (x0, x1, y0, y1, z0, z1), end-exclusive.
        """

        return ( self.x, self.x + self.length, self.y, self.y + self.width, self.z, self.z + self.height)

@dataclass(slots=True)
class Container:
    """
    Container with fixed dimensions and a list of placed boxes.
    """

    length: int
    width: int
    height: int
    placed_boxes: List[PlacedBox] = field(default_factory=list)

    def dims(self) -> Dimension3D:
        return (self.length, self.width, self.height)
    
    def volume(self) -> int:
        return self.length * self.width * self.height
    
    def used_volume(self) -> int:
        return sum(p.volume() for p in self.placed_boxes)
    
    def utilisation(self) -> float:

        if self.volume() == 0:
            return 0.0
        
        return self.used_volume() / self.volume()
    
    def clear(self) -> None:
        self.placed_boxes.clear()

@dataclass(frozen=True, slots=True)
class RandomBoxConfig:
    """
    Configuration for random box generation.
    """

    min_dimension: int = 10
    max_dimension: int = 100
    min_weight: float = 0.1
    max_weight: float = 10



def random_boxes(n: int, rng: random.Random, config: Optional[RandomBoxConfig] = None, id_prefix: str = "B") -> List[Box]:
    """
    Generate n random boxes with integer dimensions and float weights.

    Tip: keep dims in some unit like mm, and container dims in same unit.
    """

    config = config or RandomBoxConfig()
    boxes: List[Box] = []
    
    for i in range(n):
        length = rng.randint(config.min_dimention, config.max_dimention)
        width = rng.randint(config.min_dimentions, config.max_dimention)
        height = rng.randint(config.min_dimention, config.max_dimention)
        weight = rng.uniform(config.min_weight, config.max_weight)

        boxes.append(Box(box_id=f"{id_prefix}{i:03d}", length=length, width=width, height=height, weight=w))

    return boxes