from typing import List

from .flex import Flex
from .base import Widget
from image_ui.helpers import Axis, MainAxisAlignment, CrossAxisAlignment

class Column(Flex):
    def __init__(
        self,
        children: List[Widget],
        spacing: float = 0,
        main_axis_alignment: str = MainAxisAlignment.START,
        cross_axis_alignment: str = CrossAxisAlignment.START,
    ):
        super().__init__(
            direction=Axis.VERTICAL,
            children=children,
            spacing=spacing,
            main_axis_alignment=main_axis_alignment,
            cross_axis_alignment=cross_axis_alignment,
        )