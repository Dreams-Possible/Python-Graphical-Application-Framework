"""清理项目构建产物和源码缓存，保留虚拟环境。"""

# 递归清理构建目录及其内容。
import shutil

# 定位项目目录并检查清理目标。
from pathlib import Path

# 以脚本位置为准，避免误清理当前工作目录。
PROJECT_ROOT = Path(__file__).resolve().parent.parent


# 删除指定目录，跳过不存在或解析后路径发生变化的目标。
def remove_directory(directory: Path) -> None:
    # 比较实际路径，避免沿目录链接清理其他位置。
    if directory.is_dir() and directory.resolve() == directory:
        # 连同目录中的文件和子目录一起删除。
        shutil.rmtree(path=directory)
        print(f"已删除：{directory}")


# 清理可重新生成的打包文件和 Python 缓存。
def main() -> None:
    # 仅清理根目录下的构建中间文件、发布程序和字节码缓存。
    for name in (
        "build",
        "dist",
        "__pycache__",
    ):
        remove_directory(directory=PROJECT_ROOT / name)

    # 只在脚本和源码目录中查找缓存，跳过虚拟环境和项目资源。
    for name in (
        "scripts",
        "src",
        "version",
    ):
        # 递归查找各层 Python 包生成的缓存目录。
        for cache in (PROJECT_ROOT / name).rglob(pattern="__pycache__"):
            remove_directory(directory=cache)

    print("清理完成。")


# 仅在直接运行脚本时执行清理。
if __name__ == "__main__":
    main()
