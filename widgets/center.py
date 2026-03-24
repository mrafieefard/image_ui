import skia

from .base import Widget
from image_ui.helpers import Constraints,Size


class Center(Widget):
    def __init__(self, child: Widget):
        self.child = child
        self.size = Size(0, 0)
        self._child_pos = (0, 0)

    def layout(self, constraints: Constraints) -> Size:
        child_size = self.child.layout(constraints.loosen())

        width = child_size.width
        height = child_size.height

        # Expand only when bounded.
        if constraints.max_width != float("inf"):
            width = max(width, constraints.min_width, constraints.max_width)
        else:
            width = max(width, constraints.min_width)

        if constraints.max_height != float("inf"):
            height = max(height, constraints.min_height, constraints.max_height)
        else:
            height = max(height, constraints.min_height)

        width, height = constraints.constrain(width, height)
        self.size = Size(width, height)

        self._child_pos = (
            (width - child_size.width) / 2,
            (height - child_size.height) / 2,
        )
        return self.size

    def paint(self, canvas: skia.Canvas, x: float, y: float) -> None:
        cx, cy = self._child_pos
        self.child.paint(canvas, x + cx, y + cy)