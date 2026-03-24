import skia
from typing import Optional

from .base import Widget
from image_ui.helpers import Color, rgba,Constraints,Size

class Text(Widget):
    def __init__(
        self,
        text: str,
        font_size: float = 24,
        color: Color = (20, 20, 20, 255),
        font_family: Optional[str] = None,
    ):
        self.text = text
        self.font_size = font_size
        self.color = color
        self.font_family = font_family

        self.size = Size(0, 0)
        self._baseline = 0

        self._paint = skia.Paint(
            AntiAlias=True,
            Color=rgba(color),
        )

        if font_family:
            typeface = skia.Typeface(font_family)
            self._font = skia.Font(typeface, font_size)
        else:
            self._font = skia.Font(None, font_size)

    def layout(self, constraints: Constraints) -> Size:
        width = self._font.measureText(self.text, encoding=skia.TextEncoding.kUTF8)
        metrics = self._font.getMetrics()
        height = metrics.fDescent - metrics.fAscent

        width, height = constraints.constrain(width, height)
        self.size = Size(width, height)
        self._baseline = -metrics.fAscent
        return self.size

    def paint(self, canvas: skia.Canvas, x: float, y: float) -> None:
        canvas.drawString(self.text, x, y + self._baseline, self._font, self._paint)