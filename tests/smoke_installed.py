import os
import subprocess
import sys
import sysconfig
import tempfile
from importlib.metadata import distribution
from pathlib import Path

import termplot
from termplot._vendor.cjktable import width


dist = distribution("termplot")
assert dist.version == termplot.__version__ == "1.0.1"
assert dist.metadata["Requires-Python"] == ">=3.9"
assert not dist.requires
assert dist.read_text("top_level.txt").split() == ["termplot"]
assert Path(termplot.__file__).resolve() == Path(
    dist.locate_file("termplot/__init__.py")).resolve()
files = {str(path).replace("\\", "/") for path in dist.files or []}
assert "termplot/_vendor/cjktable/__init__.py" in files
assert not any(path.startswith("cjktable/") for path in files)
assert width("中文") == 4

with tempfile.TemporaryDirectory() as tmp:
    env = {**os.environ, "PYTHONIOENCODING": "cp1252", "PYTHONUTF8": "0"}
    env.pop("PYTHONPATH", None)
    result = subprocess.run(
        [sys.executable, "-m", "termplot", "--help"],
        cwd=tmp, capture_output=True, env=env,
    )
    assert result.returncode == 0, result.stderr.decode("utf-8")
    assert "零运行时依赖" in result.stdout.decode("utf-8")

    result = subprocess.run(
        [sys.executable, "-m", "termplot"],
        input="周一 10\n周二 25\n周三 18".encode("utf-8"),
        cwd=tmp, capture_output=True, env=env,
    )
    assert result.returncode == 0, result.stderr.decode("utf-8")
    output = result.stdout.decode("utf-8")
    assert "周一" in output
    assert "●" in output

    script = Path(sysconfig.get_path("scripts")) / (
        "termplot.exe" if os.name == "nt" else "termplot")
    assert script.is_file(), script
    result = subprocess.run([str(script), "--version"], cwd=tmp,
                            capture_output=True, env=env)
    assert result.returncode == 0, result.stderr.decode("utf-8")
    assert "termplot 1.0.1" in result.stdout.decode("utf-8")

print("installed smoke: OK")
