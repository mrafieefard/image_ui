import skia
from typing import List, Tuple, Optional

from ..base import Widget
from image_ui.helpers import Color, rgba,Constraints,Size, EdgeInsets

class LineChart(Widget):
    def __init__(
        self,
        values: List[float],
        width: Optional[float] = None,
        height: Optional[float] = 200,
        padding: Optional[EdgeInsets] = None,
        line_color: Color = (60, 120, 220, 255),
        axis_color: Color = (120, 120, 120, 255),
        grid_color: Color = (220, 220, 220, 255),
        point_color: Color = (60, 120, 220, 255),
        background: Optional[Color] = None,
        stroke_width: float = 3,
        point_radius: float = 4,
        show_axes: bool = True,
        show_grid: bool = True,
        grid_lines: int = 4,
        min_value: Optional[float] = None,
        max_value: Optional[float] = None,
        smooth: bool = True,
        smoothness: float = 0.2,
    ):
        self.values = values
        self.explicit_width = width
        self.explicit_height = height
        self.padding = padding or EdgeInsets(left=24, top=16, right=16, bottom=24)

        self.line_color = line_color
        self.axis_color = axis_color
        self.grid_color = grid_color
        self.point_color = point_color
        self.background = background

        self.stroke_width = stroke_width
        self.point_radius = point_radius
        self.show_axes = show_axes
        self.show_grid = show_grid
        self.grid_lines = max(0, grid_lines)

        self.user_min_value = min_value
        self.user_max_value = max_value

        self.smooth = smooth
        self.smoothness = max(0.0, min(0.5, smoothness))

        self.size = Size(0, 0)
        self._plot_rect = (0, 0, 0, 0)
        self._points: List[Tuple[float, float]] = []

    def layout(self, constraints: Constraints) -> Size:
        width = self.explicit_width
        height = self.explicit_height

        if width is None:
            width = (
                constraints.max_width if constraints.max_width != float("inf") else 300
            )
        if height is None:
            height = (
                constraints.max_height
                if constraints.max_height != float("inf")
                else 200
            )

        width, height = constraints.constrain(width, height)
        self.size = Size(width, height)

        plot_x = self.padding.left
        plot_y = self.padding.top
        plot_w = max(1, width - self.padding.horizontal)
        plot_h = max(1, height - self.padding.vertical)
        self._plot_rect = (plot_x, plot_y, plot_w, plot_h)

        self._compute_points()
        return self.size

    def _compute_points(self) -> None:
        self._points = []
        if not self.values:
            return

        plot_x, plot_y, plot_w, plot_h = self._plot_rect

        min_val = (
            self.user_min_value if self.user_min_value is not None else min(self.values)
        )
        max_val = (
            self.user_max_value if self.user_max_value is not None else max(self.values)
        )

        if min_val == max_val:
            min_val -= 1
            max_val += 1

        def norm_y(v: float) -> float:
            t = (v - min_val) / (max_val - min_val)
            return plot_y + plot_h - (t * plot_h)

        if len(self.values) == 1:
            x = plot_x + plot_w / 2
            y = norm_y(self.values[0])
            self._points.append((x, y))
            return

        step_x = plot_w / (len(self.values) - 1)

        for i, v in enumerate(self.values):
            x = plot_x + i * step_x
            y = norm_y(v)
            self._points.append((x, y))

    def _build_straight_path(self, offset_x: float, offset_y: float) -> skia.Path:
        path = skia.Path()
        if not self._points:
            return path

        x0, y0 = self._points[0]
        path.moveTo(offset_x + x0, offset_y + y0)

        for px, py in self._points[1:]:
            path.lineTo(offset_x + px, offset_y + py)

        return path

    def _build_smooth_path(self, offset_x: float, offset_y: float) -> skia.Path:
        path = skia.Path()
        pts = self._points
        n = len(pts)

        if n == 0:
            return path
        if n == 1:
            x0, y0 = pts[0]
            path.moveTo(offset_x + x0, offset_y + y0)
            return path
        if n == 2:
            x0, y0 = pts[0]
            x1, y1 = pts[1]
            path.moveTo(offset_x + x0, offset_y + y0)
            path.lineTo(offset_x + x1, offset_y + y1)
            return path

        x0, y0 = pts[0]
        path.moveTo(offset_x + x0, offset_y + y0)

        s = self.smoothness

        for i in range(n - 1):
            p0 = pts[i - 1] if i > 0 else pts[i]
            p1 = pts[i]
            p2 = pts[i + 1]
            p3 = pts[i + 2] if i + 2 < n else pts[i + 1]

            c1x = p1[0] + (p2[0] - p0[0]) * s
            c1y = p1[1] + (p2[1] - p0[1]) * s

            c2x = p2[0] - (p3[0] - p1[0]) * s
            c2y = p2[1] - (p3[1] - p1[1]) * s

            path.cubicTo(
                offset_x + c1x,
                offset_y + c1y,
                offset_x + c2x,
                offset_y + c2y,
                offset_x + p2[0],
                offset_y + p2[1],
            )

        return path

    def paint(self, canvas: skia.Canvas, x: float, y: float) -> None:
        if self.background is not None:
            bg_paint = skia.Paint(
                AntiAlias=True,
                Style=skia.Paint.kFill_Style,
                Color=rgba(self.background),
            )
            canvas.drawRect(
                skia.Rect.MakeXYWH(x, y, self.size.width, self.size.height),
                bg_paint,
            )

        plot_x, plot_y, plot_w, plot_h = self._plot_rect
        px = x + plot_x
        py = y + plot_y

        if self.show_grid and self.grid_lines > 0:
            grid_paint = skia.Paint(
                AntiAlias=True,
                Style=skia.Paint.kStroke_Style,
                StrokeWidth=1,
                Color=rgba(self.grid_color),
            )
            for i in range(self.grid_lines + 1):
                gy = py + (plot_h * i / self.grid_lines)
                canvas.drawLine(px, gy, px + plot_w, gy, grid_paint)

        if self.show_axes:
            axis_paint = skia.Paint(
                AntiAlias=True,
                Style=skia.Paint.kStroke_Style,
                StrokeWidth=1.5,
                Color=rgba(self.axis_color),
            )
            canvas.drawLine(px, py, px, py + plot_h, axis_paint)
            canvas.drawLine(px, py + plot_h, px + plot_w, py + plot_h, axis_paint)

        if not self._points:
            return

        line_paint = skia.Paint(
            AntiAlias=True,
            Style=skia.Paint.kStroke_Style,
            StrokeWidth=self.stroke_width,
            StrokeJoin=skia.Paint.kRound_Join,
            StrokeCap=skia.Paint.kRound_Cap,
            Color=rgba(self.line_color),
        )

        if self.smooth and len(self._points) >= 3:
            path = self._build_smooth_path(x, y)
        else:
            path = self._build_straight_path(x, y)

        canvas.drawPath(path, line_paint)

        point_paint = skia.Paint(
            AntiAlias=True,
            Style=skia.Paint.kFill_Style,
            Color=rgba(self.point_color),
        )
        for pt_x, pt_y in self._points:
            canvas.drawCircle(x + pt_x, y + pt_y, self.point_radius, point_paint)