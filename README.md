# termplot

> 零依赖的终端数据图表:管道丢进来,折线/柱状/散点立刻画出来。
> 渲染核心是纯函数(数据 → 字符矩阵),排版来自同系列微库 cjktable。

![Python](https://img.shields.io/badge/python-3.9%2B-blue)
![License](https://img.shields.io/badge/license-MIT-green)
![Dependencies](https://img.shields.io/badge/dependencies-0-blue)
![Tests](https://img.shields.io/badge/tests-29%20passing-success)

## ✨ 特性

- 📈 **折线图**:y 轴刻度 + 数据点 ● + 相邻列区间竖线;数据点超过画布列数时
  自动「列折叠」(每列取该桶内最小/最大值),形状不失真
- 📊 **柱状图**:横向条形,标签 CJK 对齐
- ⛺ **散点图**:纯点不连接
- 🚰 **管道友好**:`some_command | termplot`;也支持从文件读取
- 🍜 **格式自适应**:`标签 值` / `标签,值` / 纯数字行逐行混用;表头自动判断
- 🖥 **中文友好**:x 轴首尾标签与柱状图对齐来自 cjktable
- 🧪 **29 个单元测试**;GitHub Actions 三系统 × Python 3.9/3.10/3.12/3.13,真实 wheel 安装后 CI

## 📦 安装

```bash
python -m pip install "https://github.com/JAKE1266/termplot/releases/download/v1.0.1/termplot-1.0.1-py3-none-any.whl"
termplot --help
```

从源码开发:

```bash
git clone https://github.com/JAKE1266/termplot.git
cd termplot
python -m pip install -e .
```

## 🚀 快速上手

```bash
printf '周一 10\n周二 25\n周三 18' | termplot
termplot data.csv --type bar --width 80
some_command | termplot --type scatter --height 20 --json
```

### 效果预览

```
30  ┤●             │
    ┤              │
24.29  ┤              │
    ┤              │            ●            │
    ┤              │            │            │             ●
15.71  ┤              ●            │            │             │
    ┤                                        │             │
10  ┼                                        ●             │
  ───────────────────────────────────────────────────────
  周一                       周五

$ termplot --type bar (a 10 / b 5 / c 8)
a                ████████████████████████████████ 10
b                ████████████████ 5
c                ██████████████████████████ 8
```

## 🧰 参数一览

```
termplot [文件] [选项]          文件缺省时读标准输入
  -t, --type     line / bar / scatter(默认 line)
  --width N      画布宽度(默认 60)
  --height N     画布高度(默认 15;line/scatter 有效)
  -d 分隔符      字段分隔符(缺省:逗号或空白自适应)
  --header/--no-header  首行表头(缺省自动判断)
  --json         JSON 输出(含渲染好的图表字符串)
```

## ❓ 常见问题

**Q: 数据点比画布列数还多怎么办?**
自动「列折叠」:每列取该桶内最小值与最大值,既压缩显示又保留真实波动区间。

**Q: 值全相等怎么画?**
画在画布正中一行的两个 ●(不除零、不越界)。

**Q: 折线是真正的斜线吗?**
不是——字符终端的折线由「相邻列取值行之间的竖线段」近似,配合密集数据点
视觉效果接近折线。想要真正斜线可以用 Braille 点阵(会牺牲部分终端兼容性)。

**Q: 如何安装?**
当前尚未发布到 PyPI,请使用上方 GitHub Release 的 wheel;运行时依赖为 0。

## 📁 项目结构

```
termplot/
├── .github/workflows/ci.yml   # CI:真实 wheel,三系统 × Python 3.9/3.10/3.12/3.13
├── src/termplot/
│   ├── _vendor/cjktable/      # 私有内嵌的 CJK 排版实现
│   ├── core/
│   │   ├── data.py            # 文本/CSV → (标签, 数值) 序列
│   │   └── render.py          # 纯函数渲染:数据 → 字符矩阵(排版来自 cjktable)
│   └── cli.py                 # 命令行入口
├── tests/                     # 29 个单元测试与已安装包冒烟
└── pyproject.toml
```

## 🧪 开发与测试

```bash
python -m pip install -e .
python -m unittest discover -s tests -v
```

## 🗺 路线图

- [ ] Braille 点阵折线(更精细)
- [ ] 多序列叠加
- [ ] 从 csvq 直接管道联动

## 📄 许可证

[MIT](LICENSE) —— 可自由使用、修改与分发。

---

*同系列项目:[PyToolBox](https://github.com/JAKE1266/py-toolbox) 多功能工具箱 · [CashBook](https://github.com/JAKE1266/cashbook) 命令行记账本 · [gitdash](https://github.com/JAKE1266/gitdash) Git 终端仪表盘 · [DevBox](https://github.com/JAKE1266/devbox) 前端开发工具箱 · [csvq](https://github.com/JAKE1266/csvq) SQL 查 CSV · [cjktable](https://github.com/JAKE1266/cjktable) CJK 排版微库 · [duviz](https://github.com/JAKE1266/duviz) 磁盘占用可视化 · [httpoke](https://github.com/JAKE1266/httpoke) HTTP 调试工具 · [mdown](https://github.com/JAKE1266/mdown) Markdown→HTML · [msite](https://github.com/JAKE1266/msite) 静态文档站 · [crony](https://github.com/JAKE1266/crony) cron 表达式解析 · [pomo](https://github.com/JAKE1266/pomo) 番茄钟 · [filewatch](https://github.com/JAKE1266/filewatch) 目录变更监控 · [packpeek](https://github.com/JAKE1266/packpeek) 压缩包检查与安全解压 · [statline](https://github.com/JAKE1266/statline) 统计摘要 · [difftool](https://github.com/JAKE1266/difftool) 文本差异 · [wordfreq](https://github.com/JAKE1266/wordfreq) 词频统计 · [hexview](https://github.com/JAKE1266/hexview) 十六进制查看器 · [quicktodo](https://github.com/JAKE1266/quicktodo) 待办清单 · [envcheck](https://github.com/JAKE1266/envcheck) .env 校验 · [ipcalc](https://github.com/JAKE1266/ipcalc) 子网计算器*
