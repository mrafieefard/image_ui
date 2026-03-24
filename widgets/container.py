import skia
from typing import Optional

from .base import Widget
from image_ui.helpers import Color, rgba,Constraints,Size, EdgeInsets, Border, BorderSide, BorderStyle

class Container(Widget):
    def __init__(
        self,
        child: Optional[Widget] = None,
        width: Optional[float] = None,
        height: Optional[float] = None,
        padding: Optional[EdgeInsets] = None,
        margin: Optional[EdgeInsets] = None,
        background: Optional[Color] = (245, 245, 245, 255),
        border: Optional[Border] = None,
        border_radius: float = 0,
        # Legacy support for simple borders
        border_color: Optional[Color] = None,
        border_width: float = 0,
    ):
        self.child = child
        self.explicit_width = width
        self.explicit_height = height
        self.padding = padding or EdgeInsets()
        self.margin = margin or EdgeInsets()
        self.background = background
        self.border_radius = border_radius
        
        # Handle border - prefer new Border class over legacy parameters
        if border is not None:
            self.border = border
        elif border_color is not None or border_width > 0:
            # Legacy support: convert old parameters to Border
            color = border_color or (0, 0, 0, 255)
            width = border_width
            self.border = Border.all(color=color, width=width)
        else:
            self.border = None

        self.size = Size(0, 0)
        self._child_offset = (0, 0)

    def layout(self, constraints: Constraints) -> Size:
        # Apply explicit dimensions first if present.
        c = constraints
        if self.explicit_width is not None:
            c = c.tighten(width=self.explicit_width)
        if self.explicit_height is not None:
            c = c.tighten(height=self.explicit_height)

        inner_constraints = c.deflate(
            self.margin.horizontal + self.padding.horizontal,
            self.margin.vertical + self.padding.vertical,
        )

        child_size = Size(0, 0)
        if self.child:
            child_size = self.child.layout(inner_constraints)

        width = child_size.width + self.padding.horizontal + self.margin.horizontal
        height = child_size.height + self.padding.vertical + self.margin.vertical

        if self.explicit_width is not None:
            width = self.explicit_width
        if self.explicit_height is not None:
            height = self.explicit_height

        width, height = c.constrain(width, height)
        self.size = Size(width, height)

        self._child_offset = (
            self.margin.left + self.padding.left,
            self.margin.top + self.padding.top,
        )
        return self.size

    def paint(self, canvas: skia.Canvas, x: float, y: float) -> None:
        rect_x = x + self.margin.left
        rect_y = y + self.margin.top
        rect_w = max(0, self.size.width - self.margin.horizontal)
        rect_h = max(0, self.size.height - self.margin.vertical)
        rect = skia.Rect.MakeXYWH(rect_x, rect_y, rect_w, rect_h)

        if self.background is not None:
            bg_paint = skia.Paint(
                AntiAlias=True,
                Style=skia.Paint.kFill_Style,
                Color=rgba(self.background),
            )
            if self.border_radius > 0:
                canvas.drawRRect(
                    skia.RRect.MakeRectXY(rect, self.border_radius, self.border_radius),
                    bg_paint,
                )
            else:
                canvas.drawRect(rect, bg_paint)

        # Draw borders
        if self.border is not None:
            self._draw_borders(canvas, rect)

        if self.child:
            cx, cy = self._child_offset
            self.child.paint(canvas, x + cx, y + cy)

    def _draw_borders(self, canvas: skia.Canvas, rect: skia.Rect) -> None:
        """Draw borders for each side of the container."""
        if self.border is None:
            return
            
        # Draw each border side
        sides = [
            (self.border.top, 'top'),
            (self.border.right, 'right'), 
            (self.border.bottom, 'bottom'),
            (self.border.left, 'left')
        ]
        
        for border_side, side_name in sides:
            if border_side.style == BorderStyle.NONE or border_side.width <= 0:
                continue
                
            border_paint = skia.Paint(
                AntiAlias=True,
                Style=skia.Paint.kStroke_Style,
                StrokeWidth=border_side.width,
                Color=rgba(border_side.color),
            )
            
            if self.border_radius > 0:
                # For rounded corners, draw the entire border as one shape
                if side_name == 'top':  # Only draw once for rounded borders
                    canvas.drawRRect(
                        skia.RRect.MakeRectXY(rect, self.border_radius, self.border_radius),
                        border_paint
                    )
                break
            else:
                # Draw individual border sides
                self._draw_border_side(canvas, rect, border_side, side_name, border_paint)
    
    def _draw_border_side(
        self, 
        canvas: skia.Canvas, 
        rect: skia.Rect, 
        border_side: BorderSide, 
        side: str, 
        paint: skia.Paint
    ) -> None:
        """Draw a single border side."""
        x, y = rect.fLeft, rect.fTop
        w, h = rect.width(), rect.height()
        
        if side == 'top':
            canvas.drawLine(x, y, x + w, y, paint)
        elif side == 'right':
            canvas.drawLine(x + w, y, x + w, y + h, paint)
        elif side == 'bottom':
            canvas.drawLine(x + w, y + h, x, y + h, paint)
        elif side == 'left':
            canvas.drawLine(x, y + h, x, y, paint)