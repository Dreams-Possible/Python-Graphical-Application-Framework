"""在主界面上方显示一个可切换内容的应用内浮窗。"""

from typing import override

from PySide6.QtCore import Slot
from PySide6.QtGui import (
    QHideEvent,
    QPainter,
    QPaintEvent,
    QResizeEvent,
    QShowEvent,
)
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QStackedWidget,
    QToolButton,
    QVBoxLayout,
    QWidget,
)

from src import app


# 浮窗关闭按钮只绘制叉号，悬停背景由主题提供。
class _CloseButton(QToolButton):
    # 在按钮中心绘制两条对角线。
    @override
    def paintEvent(self, event: QPaintEvent) -> None:
        super().paintEvent(event)
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setPen(self.palette().windowText().color())
        painter.translate(
            self.width() / 2,
            self.height() / 2,
        )
        painter.drawLine(
            -5,
            -5,
            5,
            5,
        )
        painter.drawLine(
            -5,
            5,
            5,
            -5,
        )
        painter.end()


# 遮罩覆盖主界面，所有浮窗页面共用标题栏和关闭按钮。
class Float(QFrame):
    # 注册页面不显示浮窗，关闭时只隐藏并保留页面状态。
    def __init__(self, interface: QWidget) -> None:
        super().__init__()
        self.setObjectName("floatOverlay")
        self.hide()
        panel = QFrame(parent=self)
        panel.setObjectName("floatPanel")
        title = QLabel()
        close_button = _CloseButton()
        close_button.setObjectName("floatClose")
        close_button.setFixedSize(
            25,
            25,
        )
        close_button.clicked.connect(self.hide)
        pages = QStackedWidget()
        pages.setObjectName("floatPages")

        header = QHBoxLayout()
        header.setContentsMargins(
            12,
            5,
            6,
            5,
        )
        header.addWidget(
            title,
            stretch=1,
        )
        header.addWidget(close_button)
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(
            0,
            0,
            0,
            0,
        )
        layout.setSpacing(0)
        layout.addLayout(header)
        layout.addWidget(pages)

        self._interface = interface
        self._panel = panel
        self._title = title
        self._pages = pages
        self._active: str | None = None
        self._entries: dict[
            str,
            QWidget,
        ] = {}
        app.app_i18n.changed.connect(self._update_title)

    # 浮窗显示期间阻止键盘焦点进入底层页面，顶栏仍可使用。
    @override
    def showEvent(self, event: QShowEvent) -> None:
        super().showEvent(event)
        self._interface.setEnabled(False)

    # 关闭或注销浮窗时恢复主界面操作。
    @override
    def hideEvent(self, event: QHideEvent) -> None:
        super().hideEvent(event)
        self._interface.setEnabled(True)

    # 四周各留出可用区域的 10%。
    @override
    def resizeEvent(self, event: QResizeEvent) -> None:
        super().resizeEvent(event)
        x = self.width() // 10
        y = self.height() // 10
        self._panel.setGeometry(
            self.rect().adjusted(
                x,
                y,
                -x,
                -y,
            ),
        )

    # 切换语言时按当前页面的注册键刷新标题。
    @Slot()
    def _update_title(self) -> None:
        if self._active is not None:
            self._title.setText(app.app_i18n.translate(key=self._active))

    # 注册方提供唯一翻译键和内容控件。
    def add(
        self,
        key: str,
        widget: QWidget,
    ) -> None:
        self._entries[key] = widget
        self._pages.addWidget(widget)

    # 切换到指定页面并将浮窗置于主界面之上。
    def activate(self, key: str) -> None:
        self._pages.setCurrentWidget(self._entries[key])
        self._active = key
        self._update_title()
        self.show()
        self._pages.currentWidget().setFocus()

    # 注销当前页时一并隐藏浮窗。
    def delete(self, key: str) -> None:
        widget = self._entries.pop(key)
        if key == self._active:
            self.hide()
            self._active = None
        self._pages.removeWidget(widget)
        widget.deleteLater()
