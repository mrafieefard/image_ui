from typing import List, Tuple
import skia

from .base import Widget
from .expanded import Expanded
from image_ui.helpers import Constraints,Size,Axis, MainAxisAlignment, CrossAxisAlignment, FlexFit

class Flex(Widget):
    def __init__(
        self,
        direction: str,
        children: List[Widget],
        spacing: float = 0,
        main_axis_alignment: str = MainAxisAlignment.START,
        cross_axis_alignment: str = CrossAxisAlignment.START,
    ):
        self.direction = direction
        self.children = children
        self.spacing = spacing
        self.main_axis_alignment = main_axis_alignment
        self.cross_axis_alignment = cross_axis_alignment

        self.size = Size(0, 0)
        self._positions: List[Tuple[float, float]] = []
        self._paint_children: List[Widget] = []
        self._child_sizes: List[Size] = []

    def _is_horizontal(self) -> bool:
        return self.direction == Axis.HORIZONTAL

    def _child_constraints_for_non_flex(self, constraints: Constraints) -> Constraints:
        if self._is_horizontal():
            if (
                self.cross_axis_alignment == CrossAxisAlignment.STRETCH
                and constraints.max_height != float("inf")
            ):
                return Constraints(
                    min_width=0,
                    max_width=float("inf"),
                    min_height=constraints.max_height,
                    max_height=constraints.max_height,
                )
            return Constraints(
                min_width=0,
                max_width=float("inf"),
                min_height=0,
                max_height=constraints.max_height,
            )
        else:
            if (
                self.cross_axis_alignment == CrossAxisAlignment.STRETCH
                and constraints.max_width != float("inf")
            ):
                return Constraints(
                    min_width=constraints.max_width,
                    max_width=constraints.max_width,
                    min_height=0,
                    max_height=float("inf"),
                )
            return Constraints(
                min_width=0,
                max_width=constraints.max_width,
                min_height=0,
                max_height=float("inf"),
            )

    def _child_constraints_for_flex(
        self, constraints: Constraints, allocated_main: float, fit: str
    ) -> Constraints:
        if self._is_horizontal():
            min_w = allocated_main if fit == FlexFit.TIGHT else 0
            max_w = allocated_main
            if (
                self.cross_axis_alignment == CrossAxisAlignment.STRETCH
                and constraints.max_height != float("inf")
            ):
                return Constraints(
                    min_width=min_w,
                    max_width=max_w,
                    min_height=constraints.max_height,
                    max_height=constraints.max_height,
                )
            return Constraints(
                min_width=min_w,
                max_width=max_w,
                min_height=0,
                max_height=constraints.max_height,
            )
        else:
            min_h = allocated_main if fit == FlexFit.TIGHT else 0
            max_h = allocated_main
            if (
                self.cross_axis_alignment == CrossAxisAlignment.STRETCH
                and constraints.max_width != float("inf")
            ):
                return Constraints(
                    min_width=constraints.max_width,
                    max_width=constraints.max_width,
                    min_height=min_h,
                    max_height=max_h,
                )
            return Constraints(
                min_width=0,
                max_width=constraints.max_width,
                min_height=min_h,
                max_height=max_h,
            )

    def layout(self, constraints: Constraints) -> Size:
        self._positions = []
        self._paint_children = []
        self._child_sizes = []

        non_flex_entries = []
        flex_entries = []

        for child in self.children:
            if isinstance(child, Expanded):
                flex_entries.append(child)
            else:
                non_flex_entries.append(child)

        # First pass: layout non-flex children.
        used_main = 0.0
        max_cross = 0.0
        spacing_total = self.spacing * max(0, len(self.children) - 1)

        temp_sizes = []
        for child in self.children:
            if isinstance(child, Expanded):
                temp_sizes.append(None)
                continue

            child_constraints = self._child_constraints_for_non_flex(constraints)
            size = child.layout(child_constraints)
            temp_sizes.append(size)

            main_size = size.width if self._is_horizontal() else size.height
            cross_size = size.height if self._is_horizontal() else size.width
            used_main += main_size
            max_cross = max(max_cross, cross_size)

        # Determine available main axis space.
        max_main_constraint = (
            constraints.max_width if self._is_horizontal() else constraints.max_height
        )
        min_main_constraint = (
            constraints.min_width if self._is_horizontal() else constraints.min_height
        )

        if max_main_constraint == float("inf"):
            remaining_main = 0
        else:
            remaining_main = max(0, max_main_constraint - used_main - spacing_total)

        total_flex = sum(max(0, child.flex) for child in flex_entries)

        # Second pass: layout flex children.
        if total_flex > 0:
            flex_unit = remaining_main / total_flex if total_flex > 0 else 0

            for i, child in enumerate(self.children):
                if not isinstance(child, Expanded):
                    continue

                allocated = flex_unit * child.flex
                child_constraints = self._child_constraints_for_flex(
                    constraints, allocated, child.fit
                )
                size = child.child.layout(child_constraints)
                temp_sizes[i] = size

                main_size = size.width if self._is_horizontal() else size.height
                cross_size = size.height if self._is_horizontal() else size.width
                used_main += main_size
                max_cross = max(max_cross, cross_size)

        self._child_sizes = temp_sizes  # type: ignore

        total_main = used_main + spacing_total

        # Final size of this flex.
        if self._is_horizontal():
            width, height = constraints.constrain(
                (
                    total_main
                    if constraints.max_width == float("inf")
                    else max(
                        min_main_constraint, min(total_main, constraints.max_width)
                    )
                ),
                max_cross,
            )
        else:
            width, height = constraints.constrain(
                max_cross,
                (
                    total_main
                    if constraints.max_height == float("inf")
                    else max(
                        min_main_constraint, min(total_main, constraints.max_height)
                    )
                ),
            )

        self.size = Size(width, height)

        actual_main = width if self._is_horizontal() else height
        actual_cross = height if self._is_horizontal() else width

        leftover = max(0, actual_main - total_main)

        if self.main_axis_alignment == MainAxisAlignment.START:
            lead = 0
            between = self.spacing
        elif self.main_axis_alignment == MainAxisAlignment.CENTER:
            lead = leftover / 2
            between = self.spacing
        elif self.main_axis_alignment == MainAxisAlignment.END:
            lead = leftover
            between = self.spacing
        elif (
            self.main_axis_alignment == MainAxisAlignment.SPACE_BETWEEN
            and len(self.children) > 1
        ):
            lead = 0
            between = self.spacing + leftover / (len(self.children) - 1)
        elif (
            self.main_axis_alignment == MainAxisAlignment.SPACE_AROUND
            and len(self.children) > 0
        ):
            between = self.spacing + leftover / len(self.children)
            lead = between / 2
        elif (
            self.main_axis_alignment == MainAxisAlignment.SPACE_EVENLY
            and len(self.children) > 0
        ):
            between = self.spacing + leftover / (len(self.children) + 1)
            lead = between
        else:
            lead = 0
            between = self.spacing

        cursor = lead
        self._positions = []

        for child, size in zip(self.children, self._child_sizes):
            child_widget = child.child if isinstance(child, Expanded) else child
            self._paint_children.append(child_widget)

            child_main = size.width if self._is_horizontal() else size.height
            child_cross = size.height if self._is_horizontal() else size.width

            if (
                self.cross_axis_alignment == CrossAxisAlignment.START
                or self.cross_axis_alignment == CrossAxisAlignment.STRETCH
            ):
                cross_pos = 0
            elif self.cross_axis_alignment == CrossAxisAlignment.CENTER:
                cross_pos = (actual_cross - child_cross) / 2
            elif self.cross_axis_alignment == CrossAxisAlignment.END:
                cross_pos = actual_cross - child_cross
            else:
                cross_pos = 0

            if self._is_horizontal():
                self._positions.append((cursor, cross_pos))
            else:
                self._positions.append((cross_pos, cursor))

            cursor += child_main + between

        return self.size

    def paint(self, canvas: skia.Canvas, x: float, y: float) -> None:
        for child, (cx, cy) in zip(self._paint_children, self._positions):
            child.paint(canvas, x + cx, y + cy)