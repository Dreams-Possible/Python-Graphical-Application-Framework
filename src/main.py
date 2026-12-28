"""启动桌面应用并返回事件循环的退出状态。"""

import sys

from PySide6.QtWidgets import QApplication

from src import app
from src.features.clock import Clock
from src.features.notes import Notes
from src.features.setting import Setting
from version import (
    APP_ID,
    APP_VERSION,
)


# 保持主窗口存活，直到用户关闭窗口。
def main() -> int:
    # Qt 根据应用标识确定用户文件目录。
    application = QApplication(sys.argv)
    application.setApplicationName(APP_ID)
    app.app_log = app.Log()
    app.app_log.info(msg=f"应用启动，版本 {APP_VERSION}")

    # 初始化失败时记录完整堆栈并保留原异常。
    try:
        app.app_config = app.Config()
        app.app_theme = app.Theme()
        app.app_i18n = app.I18n()
        app.app_window = app.Window()
        # 先恢复用户偏好，再注册其余页面并打开时钟。
        _setting = Setting()
        clock = Clock()
        _notes = Notes()
        clock.activate()
        app.app_window.show()
    except Exception:
        app.app_log.exception(msg="应用初始化失败")
        raise

    # 记录并返回事件循环的退出状态。
    exit_code = application.exec()
    app.app_log.info(msg=f"应用退出，退出码 {exit_code}")
    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
