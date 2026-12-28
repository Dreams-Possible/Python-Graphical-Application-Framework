"""显示本机系统时间。"""

from datetime import datetime

from PySide6.QtCore import (
    Qt,
    QTimer,
)
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import QLabel

from src import app
from version import RESOURCE_ROOT

_PAGE_KEY = "clock.title"


# 时钟页面只显示当前时分秒。
class Clock(QLabel):
    # 立即显示时间，随后每秒刷新。
    def __init__(self) -> None:
        super().__init__()
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.setStyleSheet("font-size: 64px; font-weight: 600;")
        timer = QTimer(parent=self)
        timer.timeout.connect(self._update_time)
        timer.start(1000)
        self._update_time()
        app.app_window.interface.add(
            key=_PAGE_KEY,
            icon=QIcon(str(object=RESOURCE_ROOT / "assets/icons/clock.svg")),
            widget=self,
            position="top",
        )

    # 切换到时钟页面。
    def activate(self) -> None:
        app.app_window.interface.activate(key=_PAGE_KEY)

    # 每次读取系统时间，避免计时误差累积。
    def _update_time(self) -> None:
        self.setText(datetime.now().strftime(format="%H:%M:%S"))
