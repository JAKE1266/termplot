"""数据读取:把文本/CSV 转成 ``(标签, 数值)`` 序列。

支持三种行格式(逐行解析,可混合):

- ``标签 值``(空白分隔)
- ``标签,值``(CSV;``--delimiter`` 可指定其他分隔符)
- ``值``(仅一个数字,标签自动取序号 1..n)

首行是否为表头自动判断(第一行第二列不是数字即视为表头)。
"""

from __future__ import annotations

from pathlib import Path


def _parse_line(line: str, line_no: int, delimiter: str | None) -> tuple:
    if delimiter:
        fields = line.split(delimiter)
    elif "," in line:
        fields = line.split(",")  # 逗号分隔自适应
    else:
        fields = line.split()
    if len(fields) == 1:
        return None, fields[0], line_no
    if len(fields) == 2:
        return fields[0], fields[1], line_no
    raise ValueError(f"第 {line_no} 行字段过多(应为 1-2 列):{line!r}")


def _as_number(text: str, line_no: int) -> float:
    try:
        return float(text)
    except ValueError as exc:
        raise ValueError(f"第 {line_no} 行的值不是数字:{text!r}") from exc


def read_series(text: str, *, delimiter: str | None = None,
                has_header: bool | None = None) -> list:
    """把文本解析为 ``[(标签, 数值), ...]``。

    :param has_header: True 跳过首行表头;False 不跳;None 自动判断
    :raises ValueError: 行格式或数值非法时,错误信息带行号
    """
    if not isinstance(text, str):
        raise TypeError(f"text 必须是字符串,得到:{type(text).__name__}")
    lines = [line for line in text.replace("\r\n", "\n").split("\n") if line.strip()]
    if not lines:
        raise ValueError("没有可解析的数据行")

    raw = [_parse_line(line, line_no, delimiter)
           for line_no, line in enumerate(lines, start=1)]

    if has_header is None:  # 自动判断:首行的值字段不是数字 → 表头(仅多行时有意义)
        has_header = False
        if len(raw) >= 2:
            try:
                float(raw[0][1])
            except ValueError:
                has_header = True
    if has_header:
        raw = raw[1:]
    if not raw:
        raise ValueError("除表头外没有数据行")

    series = []
    auto_index = 0
    for label, value_text, line_no in raw:
        auto_index += 1
        series.append((label if label is not None else str(auto_index),
                       _as_number(value_text, line_no)))
    return series


def read_file(path, **kwargs) -> list:
    """从文件读取序列(UTF-8,兼容 BOM)。"""
    file = Path(path)
    if not file.is_file():
        raise FileNotFoundError(f"文件不存在:{file}")
    return read_series(file.read_text(encoding="utf-8-sig"), **kwargs)
