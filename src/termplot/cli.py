"""termplot 命令行入口。

::

    echo -e "周一 10\\n周二 20\\n周三 15" | termplot
    termplot data.csv --type bar --width 80
    termplot sensor.log --type scatter --height 20 --json
"""

from __future__ import annotations

import argparse
import json
import sys

from . import __version__
from .core.data import read_file, read_series
from .core.render import bar_chart, line_chart, scatter_chart

_TYPES = {"line": line_chart, "bar": bar_chart, "scatter": scatter_chart}


def _configure_standard_streams() -> None:
    for stream in (sys.stdin, sys.stdout, sys.stderr):
        reconfigure = getattr(stream, "reconfigure", None)
        if reconfigure is not None:
            reconfigure(encoding="utf-8", errors="replace")


def cmd_plot(args) -> int:
    try:
        if args.file:
            labels, values = zip(*read_file(args.file, delimiter=args.delimiter,
                                            has_header=args.header))
        else:
            text = sys.stdin.read()
            if not text.strip():
                print("错误:标准输入没有数据(也可以传文件路径)", file=sys.stderr)
                return 1
            labels, values = zip(*read_series(text, delimiter=args.delimiter,
                                              has_header=args.header))
        if args.type == "bar":
            chart = bar_chart(list(labels), list(values), width=args.width)
        else:
            chart = _TYPES[args.type](list(labels), list(values),
                                      width=args.width, height=args.height)
    except (ValueError, TypeError, FileNotFoundError, OSError) as exc:
        print(f"错误:{exc}", file=sys.stderr)
        return 1

    if args.json:
        print(json.dumps({
            "type": args.type,
            "labels": list(labels),
            "values": list(values),
            "count": len(values),
            "chart": chart,
        }, ensure_ascii=False, indent=2))
        return 0
    print(chart)
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="termplot",
        description="termplot —— 零运行时依赖的终端数据图表:折线 / 柱状 / 散点"
                    "(数据从文件或管道读取)",
    )
    parser.add_argument("--version", action="version", version=f"termplot {__version__}")
    parser.add_argument("file", nargs="?", default=None,
                        help="数据文件(缺省读标准输入)")
    parser.add_argument("-t", "--type", choices=tuple(_TYPES), default="line",
                        help="图表类型(默认 line)")
    parser.add_argument("--width", type=int, default=60, help="画布宽度(默认 60)")
    parser.add_argument("--height", type=int, default=15, help="画布高度(默认 15)")
    parser.add_argument("-d", "--delimiter", default=None,
                        help="字段分隔符(缺省:逗号或空白自适应)")
    parser.add_argument("--header", dest="header", action="store_true", default=None,
                        help="首行是表头(缺省自动判断)")
    parser.add_argument("--no-header", dest="header", action="store_false",
                        help="首行是数据")
    parser.add_argument("--json", action="store_true",
                        help="JSON 输出(含渲染好的图表字符串)")
    return parser


def main(argv=None) -> int:
    _configure_standard_streams()
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.width < 8 or args.height < 2:
        print("错误:--width 至少为 8,--height 至少为 2", file=sys.stderr)
        return 1
    try:
        return cmd_plot(args)
    except KeyboardInterrupt:
        print("\n已取消。")
        return 130
    except BrokenPipeError:
        return 0
    except (ValueError, TypeError, OSError) as exc:
        print(f"错误:{exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
