from .center import Center
from .column import Column
from .expanded import Expanded
from .flex import Flex
from .row import Row
from .text import Text
from .charts.line_chart import LineChart
from .container import Container

from .base import Widget
from image_ui.helpers import Constraints

from PIL import Image,ImageFile
import skia
import io

def render(widget: Widget, width: int, height: int) -> ImageFile:
    surface = skia.Surface(width, height)
    canvas = surface.getCanvas()
    constraints = Constraints(max_width=width, max_height=height)
    widget.layout(constraints)
    widget.paint(canvas, 0, 0)
    
    image = surface.makeImageSnapshot()
    data = image.encodeToData()
    
    io_data = io.BytesIO(data)
    io_data.seek(0)
    
    return Image.open(io_data)