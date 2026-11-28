# 更新日志

本项目遵循 [Keep a Changelog](https://keepachangelog.com/zh-CN/1.1.0/) 格式,
版本号遵循 [语义化版本](https://semver.org/lang/zh-CN/)。

## [1.0.1] - 2026-11-28

### 修复
- cjktable 移入私有 `termplot._vendor` 命名空间,移除 Git 运行时依赖与顶级包冲突
- src 布局 CI 改为在仓库外安装真实 wheel 后运行测试与冒烟,不再依赖 `PYTHONPATH`
- Windows 旧编码终端下的中文帮助、图表与错误输出统一为 UTF-8

### 发布
- wheel/sdist 构建与 `twine check` 纳入 CI;Ubuntu 固定 24.04 以支持 Python 3.9
- CI 覆盖 Ubuntu、Windows、macOS × Python 3.9/3.10/3.12/3.13,共 13 个作业
- 测试总数达 29 项,并新增已安装包元数据、模块、控制台入口冒烟
- sdist 显式包含更新日志和测试文件

## [1.0.0] - 2026-11-21

### 新增
- 三种图表:折线(列折叠 + 区间竖线)、柱状(横向)、散点(纯点)
- 数据输入:文件或标准输入;`标签 值` / `标签,值` / 纯数字行自适应,
  表头自动判断(可用 `--header`/`--no-header` 覆盖)
- `--width` / `--height` 画布尺寸;y 轴刻度与 x 轴首尾标签(CJK 对齐)
- `--json` 结构化输出(含渲染好的图表字符串)
- 渲染核心为纯函数(数据 → 字符矩阵);排版复用同系列微库 cjktable
- 28 个单元测试;GitHub Actions 三系统 × 三 Python 版本 CI
