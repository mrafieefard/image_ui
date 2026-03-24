from dataclasses import dataclass
from typing import Optional, Tuple

@dataclass
class Constraints:
    min_width: float = 0
    max_width: float = float("inf")
    min_height: float = 0
    max_height: float = float("inf")

    def constrain(self, width: float, height: float) -> Tuple[float, float]:
        width = min(max(width, self.min_width), self.max_width)
        height = min(max(height, self.min_height), self.max_height)
        return width, height

    def loosen(self) -> "Constraints":
        return Constraints(
            min_width=0,
            max_width=self.max_width,
            min_height=0,
            max_height=self.max_height,
        )

    def deflate(self, dx: float, dy: float) -> "Constraints":
        max_w = (
            max(0, self.max_width - dx)
            if self.max_width != float("inf")
            else float("inf")
        )
        max_h = (
            max(0, self.max_height - dy)
            if self.max_height != float("inf")
            else float("inf")
        )
        min_w = max(0, self.min_width - dx)
        min_h = max(0, self.min_height - dy)
        return Constraints(min_w, max_w, min_h, max_h)

    def tighten(
        self, width: Optional[float] = None, height: Optional[float] = None
    ) -> "Constraints":
        return Constraints(
            min_width=width if width is not None else self.min_width,
            max_width=width if width is not None else self.max_width,
            min_height=height if height is not None else self.min_height,
            max_height=height if height is not None else self.max_height,
        )
