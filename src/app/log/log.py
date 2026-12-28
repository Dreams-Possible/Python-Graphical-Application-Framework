"""每次启动创建独立日志文件，有终端时同步输出。"""

import logging
import os
import sys
from datetime import datetime
from pathlib import Path
from typing import override

from PySide6.QtCore import QStandardPaths

from version import APP_ID

LOG_FORMAT = (
    "[%(levelname)s] | %(asctime)s | %(threadName)s | "
    "%(filename)s:%(lineno)d | %(message)s"
)


# 只给终端的等级标签着色，避免修改文件输出共用的日志记录。
class _TerminalFormatter(logging.Formatter):
    COLORS = {
        "DEBUG": 90,
        "INFO": 32,
        "WARNING": 33,
        "ERROR": 31,
        "CRITICAL": 35,
    }

    # 在等级标签结束后立即恢复终端默认颜色。
    @override
    def format(self, record: logging.LogRecord) -> str:
        text = super().format(record=record)
        color = self.COLORS.get(record.levelname)
        label = f"[{record.levelname}]"
        return f"\033[{color}m{label}\033[0m{text.removeprefix(label)}"


# 复用标准日志接口，默认记录 INFO 及以上级别。
class Log(logging.Logger):
    # 文件和终端使用相同格式，保留调用位置和线程名。
    def __init__(self) -> None:
        super().__init__(
            name=APP_ID,
            level=logging.INFO,
        )
        formatter = logging.Formatter(fmt=LOG_FORMAT)

        # 单文件打包的窗口程序可能没有标准错误流。
        if sys.stderr is not None:
            terminal = logging.StreamHandler()
            if sys.stderr.isatty() and "NO_COLOR" not in os.environ:
                terminal.setFormatter(fmt=_TerminalFormatter(fmt=LOG_FORMAT))
            else:
                terminal.setFormatter(fmt=formatter)
            self.addHandler(hdlr=terminal)

        directory = Path(
            QStandardPaths.writableLocation(
                QStandardPaths.StandardLocation.AppLocalDataLocation,
            ),
        ) / "logs"
        # 日志目录不可写时保留终端输出，允许应用继续启动。
        path: Path | None
        try:
            directory.mkdir(
                parents=True,
                exist_ok=True,
            )
            path = directory / f"session-{datetime.now():%Y%m%d-%H%M%S-%f}.log"
            file = logging.FileHandler(
                filename=path,
                encoding="utf-8",
            )
        except OSError:
            path = None
            self.exception(msg="无法创建日志文件")
        else:
            file.setFormatter(fmt=formatter)
            self.addHandler(hdlr=file)

        self.path = path
