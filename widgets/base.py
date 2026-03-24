import skia

from image_ui.helpers import Constraints,Size

class Widget:
    def layout(self, constraints: Constraints) -> Size:
        raise NotImplementedError

    def paint(self, canvas: skia.Canvas, x: float, y: float) -> None:
        raise NotImplementedError