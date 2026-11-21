"""支持 ``python -m termplot`` 直接运行。"""

import sys

from termplot.cli import main

if __name__ == "__main__":
    sys.exit(main())
