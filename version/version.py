"""集中保存软件身份信息和资源路径。"""

import sys
from pathlib import Path

# 打包后使用 PyInstaller 解包目录，开发时由启动脚本将工作目录设为项目根目录。
RESOURCE_ROOT = Path(
    getattr(
        sys,
        "_MEIPASS",
        Path.cwd(),
    ),
)

APP_NAME = "Python Graphical Application"
APP_ID = "PythonGraphicalApplication"
APP_VERSION = "0.1.0"


# 打包脚本直接运行此文件时只读取发布名称。
if __name__ == "__main__":
    print(APP_NAME)
