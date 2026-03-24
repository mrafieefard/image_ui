from typing import Optional
from dataclasses import dataclass

from .enums import BorderStyle
from .colors import Color


@dataclass
class BorderSide:
    """Describes one side of a border."""
    
    color: Color = (0, 0, 0, 255)  # Black by default
    width: float = 1.0
    style: str = BorderStyle.SOLID
    
    @classmethod
    def none(cls) -> "BorderSide":
        """Creates a BorderSide with no border."""
        return cls(color=(0, 0, 0, 0), width=0.0, style=BorderStyle.NONE)


@dataclass  
class Border:
    """Describes all four sides of a border."""
    
    top: BorderSide
    right: BorderSide
    bottom: BorderSide
    left: BorderSide
    
    @classmethod
    def all(
        cls, 
        color: Color = (0, 0, 0, 255), 
        width: float = 1.0, 
        style: str = BorderStyle.SOLID
    ) -> "Border":
        """Creates a Border with the same BorderSide for all sides."""
        side = BorderSide(color=color, width=width, style=style)
        return cls(top=side, right=side, bottom=side, left=side)
    
    @classmethod
    def symmetric(
        cls,
        vertical: Optional[BorderSide] = None,
        horizontal: Optional[BorderSide] = None
    ) -> "Border":
        """Creates a Border with symmetric BorderSides."""
        v_side = vertical or BorderSide.none()
        h_side = horizontal or BorderSide.none()
        return cls(top=v_side, right=h_side, bottom=v_side, left=h_side)
    
    @classmethod
    def only(
        cls,
        top: Optional[BorderSide] = None,
        right: Optional[BorderSide] = None, 
        bottom: Optional[BorderSide] = None,
        left: Optional[BorderSide] = None
    ) -> "Border":
        """Creates a Border with individual BorderSides for each side."""
        return cls(
            top=top or BorderSide.none(),
            right=right or BorderSide.none(),
            bottom=bottom or BorderSide.none(), 
            left=left or BorderSide.none()
        )