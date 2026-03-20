import sys
import subprocess

# 先安装包
subprocess.check_call([sys.executable, "-m", "pip", "install", "pandas", "numpy", "matplotlib", "seaborn", "--quiet"])

# 然后导入
print("Python路径:", sys.executable)
print("\n正在导入包...")

try:
    import pandas as pd
    print("pandas 导入成功，版本:", pd.__version__)
except ImportError as e:
    print("pandas 导入失败:", e)

try:
    import numpy as np
    print("numpy 导入成功，版本:", np.__version__)
except ImportError as e:
    print("numpy 导入失败:", e)

try:
    import matplotlib
    print("matplotlib 导入成功，版本:", matplotlib.__version__)
except ImportError as e:
    print("matplotlib 导入失败:", e)

try:
    import seaborn as sns
    print("seaborn 导入成功，版本:", sns.__version__)
except ImportError as e:
    print("seaborn 导入失败:", e)

print("\n所有包检查完成!")
