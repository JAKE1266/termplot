"""termplot —— 零依赖的终端数据图表(折线 / 柱状 / 散点)。

::

    from termplot import bar_chart, line_chart, read_series

    labels, values = read_series("周一 10\\n周二 20\\n周三 15")
    print(line_chart(labels, values))
"""

from termplot.core.data import read_series
from termplot.core.render import bar_chart, line_chart, scatter_chart

__version__ = "1.0.0"

__all__ = ["bar_chart", "line_chart", "read_series", "scatter_chart", "__version__"]
