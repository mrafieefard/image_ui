from typing import Tuple
import skia

Color = Tuple[int, int, int, int]  # RGBA


def rgba(color: Color) -> int:
    """Convert (R, G, B, A) -> Skia ARGB color."""
    r, g, b, a = color
    return skia.ColorSetARGB(a, r, g, b)

class Colors:
    BLACK: Color = (0, 0, 0, 255)
    WHITE: Color = (255, 255, 255, 255)
    RED: Color = (255, 0, 0, 255)
    GREEN: Color = (0, 255, 0, 255)
    BLUE: Color = (0, 0, 255, 255)
    TRANSPARENT: Color = (0, 0, 0, 0)