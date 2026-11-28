"""数据读取、图表渲染与 CLI 端到端测试。"""

import contextlib
import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from termplot import bar_chart, line_chart, read_series, scatter_chart
from termplot.cli import main


class ReadSeriesTest(unittest.TestCase):
    def test_label_value_lines(self):
        series = read_series("周一 10\n周二 20\n周三 15")
        self.assertEqual(series, [("周一", 10.0), ("周二", 20.0), ("周三", 15.0)])

    def test_comma_csv(self):
        series = read_series("a,1\nb,2.5")
        self.assertEqual(series, [("a", 1.0), ("b", 2.5)])

    def test_plain_values(self):
        series = read_series("10\n20\n30")
        self.assertEqual([label for label, _ in series], ["1", "2", "3"])

    def test_header_autodetect(self):
        series = read_series("label,value\na,1\nb,2")
        self.assertEqual(series, [("a", 1.0), ("b", 2.0)])

    def test_explicit_header(self):
        series = read_series("name 10\nscore 20", has_header=True)
        self.assertEqual(len(series), 1)  # 只剩第二行

    def test_custom_delimiter(self):
        series = read_series("a;1\nb;2", delimiter=";")
        self.assertEqual(series, [("a", 1.0), ("b", 2.0)])

    def test_bad_number_reports_line(self):
        with self.assertRaises(ValueError) as ctx:
            read_series("a 1\nb xyz")
        self.assertIn("第 2 行", str(ctx.exception))

    def test_too_many_fields(self):
        with self.assertRaises(ValueError):
            read_series("a 1 extra")

    def test_empty(self):
        with self.assertRaises(ValueError):
            read_series("")
        with self.assertRaises(ValueError):
            read_series("only,header\n")


class LineChartTest(unittest.TestCase):
    def test_basic_shape(self):
        out = line_chart(["a", "b", "c"], [0, 50, 100], width=40, height=10)
        lines = out.splitlines()
        self.assertEqual(len(lines), 10 + 2)  # 画布 + 底轴 + 标签行
        self.assertIn("●", out)
        self.assertIn("┤", out)
        self.assertIn("┼", out)

    def test_higher_values_on_top(self):
        out = line_chart(["a", "b"], [0, 100], width=30, height=10)
        rows = out.splitlines()
        top_row, bottom_row = rows[0], rows[-3]
        self.assertIn("●", top_row)      # 最大值在顶部
        self.assertIn("●", bottom_row)   # 最小值在底部

    def test_connectors_in_line_not_scatter(self):
        labels, values = ["a", "b", "c", "d"], [0, 30, 60, 100]
        self.assertIn("│", line_chart(labels, values, width=40, height=10))
        self.assertNotIn("│", scatter_chart(labels, values, width=40, height=10))

    def test_constant_values_middle_row(self):
        out = line_chart(["a", "b"], [5, 5], width=30, height=10)
        self.assertEqual(out.count("●"), 2)
        self.assertNotIn("│", out)

    def test_downsampling_keeps_range(self):
        values = [((i * 37) % 100) for i in range(500)]  # 500 点压进 30 列
        out = line_chart([str(i) for i in range(500)], values, width=30, height=10)
        self.assertIn("●", out)
        self.assertIn("│", out)

    def test_axis_labels(self):
        out = line_chart(["a", "b"], [0, 100], width=40, height=10)
        self.assertIn("100", out)
        self.assertIn("0", out)


class BarChartTest(unittest.TestCase):
    def test_scaling_and_alignment(self):
        from termplot._vendor.cjktable import width
        out = bar_chart(["销量", "another"], [10, 5])
        lines = [l for l in out.splitlines()]
        self.assertGreater(lines[0].count("█"), lines[1].count("█"))
        # cjktable 对齐不变式:条形起始列一致
        self.assertEqual(len({width(l.split("█")[0]) for l in lines}), 1)

    def test_zero_value_no_bar(self):
        out = bar_chart(["a", "b"], [0, 10])
        zero_line = [l for l in out.splitlines() if l.strip().startswith("a")][0]
        self.assertNotIn("█", zero_line)

    def test_validation(self):
        with self.assertRaises(ValueError):
            bar_chart(["a", "b"], [])          # 无数据
        with self.assertRaises(TypeError):
            bar_chart(["a"], ["x"])            # 非数字


class ValidationTest(unittest.TestCase):
    def test_label_value_mismatch(self):
        with self.assertRaises(ValueError):
            line_chart(["a", "b"], [1])

    def test_type_error(self):
        with self.assertRaises(TypeError):
            line_chart(["a"], ["x"])

    def test_size_limits(self):
        with self.assertRaises(ValueError):
            line_chart(["a", "b"], [1, 2], height=1)
        with self.assertRaises(ValueError):
            line_chart(["a", "b"], [1, 2], width=3)


class CliTest(unittest.TestCase):
    def run_cli(self, *args, stdin: str = ""):
        backup = sys.stdin
        stdout, stderr = io.StringIO(), io.StringIO()
        sys.stdin = io.StringIO(stdin)
        try:
            with contextlib.redirect_stdout(stdout), \
                    contextlib.redirect_stderr(stderr):
                code = main(list(args))
        finally:
            sys.stdin = backup
        return code, stdout.getvalue(), stderr.getvalue()

    def test_stdin_line_chart(self):
        code, out, err = self.run_cli(stdin="周一 10\n周二 25\n周三 18")
        self.assertEqual(code, 0, err)
        self.assertIn("●", out)
        self.assertIn("周一", out)

    def test_json_output(self):
        code, out, _ = self.run_cli("--json", stdin="a 1\nb 2")
        self.assertEqual(code, 0)
        data = json.loads(out)
        self.assertEqual(data["labels"], ["a", "b"])
        self.assertEqual(data["values"], [1.0, 2.0])
        self.assertIn("chart", data)

    def test_bar_type(self):
        code, out, _ = self.run_cli("--type", "bar", stdin="x 10\ny 5")
        self.assertEqual(code, 0)
        self.assertIn("█", out)

    def test_file_input(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "data.txt"
            path.write_text("a 1\nb 9\n", encoding="utf-8")
            code, out, _ = self.run_cli(str(path), "--type", "scatter")
        self.assertEqual(code, 0)
        self.assertNotIn("│", out)

    def test_bad_data_exit_code(self):
        code, _, err = self.run_cli(stdin="a abc")
        self.assertEqual(code, 1)
        self.assertIn("不是数字", err)

    def test_empty_stdin(self):
        code, _, err = self.run_cli()
        self.assertEqual(code, 1)
        self.assertIn("没有数据", err)

    def test_size_guard(self):
        code, _, err = self.run_cli("--width", "3", stdin="a 1")
        self.assertEqual(code, 1)
        self.assertIn("至少", err)


class LegacyEncodingCliTest(unittest.TestCase):
    def test_utf8_output_under_legacy_encoding(self):
        env = {**os.environ, "PYTHONIOENCODING": "cp1252", "PYTHONUTF8": "0"}
        result = subprocess.run(
            [sys.executable, "-m", "termplot"],
            input="周一 10\n周二 25\n周三 18".encode("utf-8"),
            capture_output=True,
            env=env,
        )
        self.assertEqual(result.returncode, 0, result.stderr.decode("utf-8"))
        output = result.stdout.decode("utf-8")
        self.assertIn("周一", output)
        self.assertIn("●", output)


if __name__ == "__main__":
    unittest.main()
