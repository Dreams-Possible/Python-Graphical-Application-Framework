"""准备项目环境，将桌面应用及资源打包到 dist 目录。"""

# 调用项目自举入口、版本脚本和打包工具。
import subprocess

# 获取当前解释器和操作系统类型。
import sys

# 拼接跨平台的文件路径。
from pathlib import Path

# 从脚本所在的 scripts 目录向上定位项目根目录。
PROJECT_ROOT = Path(__file__).resolve().parent.parent
# Windows 和其他系统的虚拟环境解释器位置不同。
VENV_PYTHON = (
    PROJECT_ROOT
    / ".venv"
    / ("Scripts/python.exe" if sys.platform == "win32" else "bin/python")
)


# 复用项目自举流程，依赖就绪后只打包应用入口。
def main() -> None:
    subprocess.run(
        # --setup-only 只准备虚拟环境和依赖，不打开应用窗口。
        args=[
            sys.executable,
            "main.py",
            "--setup-only",
        ],
        # 环境准备失败时中止打包。
        check=True,
        # 从项目根目录解析相对路径，允许从其他目录调用构建脚本。
        cwd=PROJECT_ROOT,
    )

    # 从版本脚本读取发布名称，去掉输出末尾的换行符。
    name = subprocess.check_output(
        args=[
            VENV_PYTHON,
            "version/version.py",
        ],
        cwd=PROJECT_ROOT,
        # 将标准输出解码为字符串，供 --name 使用。
        text=True,
    ).strip()

    command: list[str | Path] = [
        # 用项目虚拟环境中的 Python 运行 PyInstaller 模块。
        VENV_PYTHON,
        "-m",
        "PyInstaller",
        # 指定发布程序的名称。
        "--name",
        name,
        # 在 Windows 和 macOS 上启动图形界面时不打开控制台。
        "--windowed",
        # 将程序及依赖打包为单个可执行文件。
        "--onefile",
        # 覆盖同名构建产物时不再询问。
        "--noconfirm",
        # 将资源打包到 assets 目录，源路径使用绝对路径以免受 spec 位置影响。
        "--add-data",
        f"{PROJECT_ROOT / 'assets'}:assets",
        # 让打包工具能从项目根目录找到 src 和 version 包。
        "--paths",
        PROJECT_ROOT,
        # 将生成的打包配置放入 build，便于统一清理。
        "--specpath",
        "build",
        # 发布程序直接启动应用，跳过开发环境自举。
        "src/main.py",
    ]
    # 等待打包完成，失败时抛出异常并保留打包工具的诊断输出。
    subprocess.run(
        args=command,
        check=True,
        cwd=PROJECT_ROOT,
    )
    print(f"构建完成：{PROJECT_ROOT / 'dist'}")


# 仅在直接运行脚本时执行打包。
if __name__ == "__main__":
    main()
