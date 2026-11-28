"""图表渲染(纯函数):数据 → 字符画布。

排版与对齐借助同系列微库 cjktable(https://github.com/JAKE1266/cjktable)。
折线/散点使用「列折叠」:数据点数超过画布列数时,每列取该桶内最小/最大值,
既保证不越界也保留真实的区间形状。
"""

from __future__ import annotations

from termplot._vendor.cjktable import pad, truncate

_BAR_WIDTH = 32
_AXIS_GAP = 2


def _fmt(value: float) -> str:
    if abs(value) >= 1e6:
        return f"{value:.0f}"
    text = f"{value:.2f}".rstrip("0").rstrip(".")
    return text or "0"


def _plot_columns(values: list, plot_cols: int) -> list:
    """把 n 个值折叠到 plot_cols 列,每列记录该桶内 (min, max)。"""
    n = len(values)
    columns: list = [None] * plot_cols
    if n == 1:
        columns[0] = (values[0], values[0])
        return columns
    if n <= plot_cols:
        for i, value in enumerate(values):
            col = round(i / (n - 1) * (plot_cols - 1))
            existing = columns[col]
            if existing is None:
                columns[col] = (value, value)
            else:
                columns[col] = (min(existing[0], value), max(existing[1], value))
        return columns
    bucket = n / plot_cols
    for col in range(plot_cols):
        start = round(col * bucket)
        end = max(start + 1, round((col + 1) * bucket))
        segment = values[start:end]
        columns[col] = (min(segment), max(segment))
    return columns


def _row_of(value: float, lo: float, span: float, height: int) -> int:
    """值 → 行号(0 = 画布顶 = 最大值)。"""
    if span == 0:
        return height // 2
    return round((1 - (value - lo) / span) * (height - 1))


def _axis_canvas(labels, values, width: int, height: int, fill: bool = True) -> tuple:
    """构建带 y 轴的字符画布;``fill=False`` 时不画列内竖线连接(散点)。"""
    lo, hi = min(values), max(values)
    span = hi - lo
    gutter = max(len(_fmt(hi)), len(_fmt(lo))) + _AXIS_GAP
    plot_cols = max(4, width - gutter - 1)
    columns = _plot_columns(values, plot_cols)
    canvas = [[" "] * plot_cols for _ in range(height)]

    prev_row = None
    for col, bucket in enumerate(columns):
        if bucket is None:
            continue
        top = _row_of(bucket[1], lo, span, height)
        bottom = _row_of(bucket[0], lo, span, height)
        if fill and prev_row is not None:
            # 相邻两列的取值行之间补竖线,视觉上连成折线
            lo_row, hi_row = min(prev_row, top), max(prev_row, top)
            for row in range(lo_row, hi_row + 1):
                if canvas[row][col] == " ":
                    canvas[row][col] = "│"
        canvas[top][col] = "●"
        if bottom != top:
            canvas[bottom][col] = "●"
            if fill:
                for row in range(top + 1, bottom):
                    if canvas[row][col] == " ":
                        canvas[row][col] = "│"
        prev_row = top

    tick_rows = sorted({round(i / 3 * (height - 1)) for i in range(4)})
    lines = []
    for row in range(height - 1, -1, -1):  # 自顶向下输出
        tick_value = lo + span * row / (height - 1) if height > 1 else lo
        label = _fmt(tick_value) if row in tick_rows else ""
        axis = "┼" if row == 0 else "┤"
        lines.append(f"{pad(label, gutter - 2, 'right')}{_AXIS_GAP * ' '}{axis}"
                     + "".join(canvas[row]))
    bottom = pad(truncate(labels[0], 12), plot_cols // 2)
    bottom += truncate(labels[-1], max(4, plot_cols - plot_cols // 2))
    lines.append(" " * (gutter - 2) + "─" * plot_cols)
    lines.append(" " * (gutter - 2) + bottom)
    return lines, gutter, plot_cols


def line_chart(labels, values, width: int = 60, height: int = 15) -> str:
    """折线图:点间用 │ 连接,数据密集时按列折叠取区间。"""
    _validate(labels, values, width, height)
    return "\n".join(_axis_canvas(labels, values, width, height)[0])


def scatter_chart(labels, values, width: int = 60, height: int = 15) -> str:
    """散点图:只画点,不连接。"""
    _validate(labels, values, width, height)
    lines, _gutter, _cols = _axis_canvas(labels, values, width, height, fill=False)
    return "\n".join(lines)


def bar_chart(labels, values, width: int = 60) -> str:
    """横向柱状图:标签 + 条形 + 数值(排版来自 cjktable)。"""
    _validate(labels, values, 0, 0)
    largest = max(values) or 1
    lines = []
    for label, value in zip(labels, values):
        blocks = max(1, round(value / largest * _BAR_WIDTH)) if value else 0
        note = f"{value:g}"
        lines.append(f"{pad(truncate(str(label), 14), 16)} {'█' * blocks} {note}")
    return "\n".join(lines)


def _validate(labels, values, width: int, height: int) -> None:
    if not values:
        raise ValueError("至少需要一个数据点")
    if len(labels) != len(values):
        raise ValueError(f"标签数({len(labels)})与数值数({len(values)})不一致")
    if any(isinstance(v, bool) or not isinstance(v, (int, float)) for v in values):
        raise TypeError("数值列表必须全是数字")
    if height and height < 2:
        raise ValueError(f"height 至少为 2:{height}")
    if width and width < 8:
        raise ValueError(f"width 至少为 8:{width}")
