"""检查项目运行环境，然后将启动工作交给 src/main.py。"""

# 统一包名的分隔符。
import re

# 调用项目解释器运行 pip 和应用。
import subprocess

# 读取平台信息和启动参数。
import sys

# 创建虚拟环境。
import venv

# 处理跨平台路径。
from pathlib import Path

# 以入口文件为基准定位项目。
PROJECT_ROOT = Path(__file__).resolve().parent
# 项目虚拟环境。
VENV_ROOT = PROJECT_ROOT / ".venv"
# 运行和打包依赖清单。
REQUIREMENTS_FILE = PROJECT_ROOT / "requirements.txt"
# 按平台选择虚拟环境解释器。
VENV_PYTHON = VENV_ROOT / (
    "Scripts/python.exe" if sys.platform == "win32" else "bin/python"
)

# --require-virtualenv：仅允许在虚拟环境中运行 pip，避免误装到系统环境。
# --disable-pip-version-check：跳过 pip 自身的更新检查，不影响项目依赖版本校验。
PIP = (
    VENV_PYTHON,
    "-m",
    "pip",
    "--require-virtualenv",
    "--disable-pip-version-check",
)


# 检查 .venv 目录是否存在。
def has_environment() -> bool:
    return VENV_ROOT.is_dir()


# 创建带 pip 的虚拟环境。
def create_environment() -> None:
    print(f"[environment] 创建虚拟环境：{VENV_ROOT}")
    venv.create(
        env_dir=VENV_ROOT,
        with_pip=True,
    )


# 按清单安装依赖，失败时停止启动。
def install_dependencies() -> None:
    print("[environment] 安装项目依赖...")
    subprocess.run(
        args=[
            *PIP,
            "install",
            "-r",
            REQUIREMENTS_FILE,
        ],
        check=True,
    )


# 核对清单中的依赖及其指定版本。
def has_required_dependencies() -> bool:
    result = subprocess.run(
        # 展开 PIP 中的公共参数，按“包名==版本号”逐行列出已安装的包。
        args=[
            *PIP,
            "list",
            "--format=freeze",
        ],
        # pip 返回非零退出码时抛出异常，避免把查询失败误判为缺少依赖。
        check=True,
        # 将标准输出保存到 result.stdout，供后续逐行比对。
        stdout=subprocess.PIPE,
        # 将输出解码为字符串，便于拆分包名和版本号。
        text=True,
    )

    installed = set()
    # 提取环境中已安装的包名和版本号，统一格式化包名为小写短横线分隔。
    for line in result.stdout.splitlines():
        (
            name,
            _,
            version,
        ) = line.partition("==")
        # 格式化包名，统一分隔符为短横线，版本号保留原样进行严格比较。
        installed.add(
            (
                re.sub(
                    pattern=r"[-_.]+",
                    repl="-",
                    string=name.lower(),
                ),
                version,
            ),
        )

    # 检查依赖清单中的依赖是否已安装。
    for line in REQUIREMENTS_FILE.read_text(encoding="utf-8-sig").splitlines():
        (
            name,
            _,
            version,
        ) = line.partition("==")
        if not version.strip() or "*" in version:
            raise ValueError(f"依赖必须明确指定版本（包名==版本号）：{line}")
        if (
            re.sub(
                pattern=r"[-_.]+",
                repl="-",
                string=name.strip().lower(),
            ),
            version.strip(),
        ) not in installed:
            return False
    return True


# 新环境直接安装依赖，已有环境按需安装。
def main() -> int:
    # 检查环境是否存在
    if not has_environment():
        # 创建环境
        create_environment()
        # 安装依赖
        install_dependencies()
    # 检查依赖是否完整
    elif not has_required_dependencies():
        # 安装依赖。
        install_dependencies()

    # 打包前只准备环境，不启动界面。
    if "--setup-only" in sys.argv[1:]:
        return 0

    # 在项目根目录启动应用，透传参数和退出码。
    return subprocess.call(
        args=[
            VENV_PYTHON,
            "-m",
            "src.main",
            *sys.argv[1:],
        ],
        cwd=PROJECT_ROOT,
    )


# 将应用退出码返回给调用方。
if __name__ == "__main__":
    raise SystemExit(main())
