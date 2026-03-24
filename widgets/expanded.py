import skia

from .base import Widget
from image_ui.helpers import Constraints,Size,FlexFit

class Expanded(Widget):
    """
    A marker widget used only inside Flex/Row/Column.
    """

    def __init__(self, child: Widget, flex: int = 1, fit: str = FlexFit.TIGHT):
        self.child = child
        self.flex = flex
        self.fit = fit
        self.size = Size(0, 0)

    def layout(self, constraints: Constraints) -> Size:
        # Normally Flex handles this.
        self.size = self.child.layout(constraints)
        return self.size

    def paint(self, canvas: skia.Canvas, x: float, y: float) -> None:
        self.child.paint(canvas, x, y)