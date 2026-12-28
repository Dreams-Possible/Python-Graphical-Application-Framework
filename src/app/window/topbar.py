"""在顶栏排列应用图标、标题栏菜单和窗口控制按钮。"""

from collections.abc import Callable
from typing import override

from PySide6.QtCore import (
    QEvent,
    QPointF,
    QRectF,
    Qt,
)
from PySide6.QtGui import (
    QIcon,
    QMouseEvent,
    QPainter,
    QPaintEvent,
)
from PySide6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QToolButton,
    QWidget,
)

from version import RESOURCE_ROOT

from .titlebar import TitleBar


# 使用按钮中心作为绘图原点，保留 Qt 的悬停和按压反馈。
class _WindowButton(QToolButton):
    # 设置按钮标识、点击区域和回调。
    def __init__(
        self,
        control: str,
        action: Callable[
            [],
            object,
        ],
    ) -> None:
        super().__init__()
        self.setObjectName(control)
        self.setAutoRaise(True)
        self.setFixedSize(
            45,
            35,
        )
        self.clicked.connect(action)

    # 在 Qt 绘制按钮背景后绘制窗口控制图标。
    @override
    def paintEvent(self, event: QPaintEvent) -> None:
        super().paintEvent(event)
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.translate(
            self.width() / 2,
            self.height() / 2,
        )
        painter.setPen(self.palette().windowText().color())
        if self.objectName() == "closeButton":
            if self.underMouse():
                painter.setPen(Qt.GlobalColor.white)
            painter.drawLine(
                QPointF(
                    -5,
                    -5,
                ),
                QPointF(
                    5,
                    5,
                ),
            )
            painter.drawLine(
                QPointF(
                    -5,
                    5,
                ),
                QPointF(
                    5,
                    -5,
                ),
            )
        elif self.objectName() == "minimizeButton":
            painter.drawLine(
                QPointF(
                    -5,
                    0,
                ),
                QPointF(
                    5,
                    0,
                ),
            )
        elif self.objectName() == "maximizeButton":
            if self.window().isMaximized():
                painter.drawRect(
                    QRectF(
                        -5,
                        -2,
                        7,
                        7,
                    ),
                )
                painter.drawPolyline(
                    [
                        QPointF(
                            -2,
                            -2,
                        ),
                        QPointF(
                            -2,
                            -5,
                        ),
                        QPointF(
                            5,
                            -5,
                        ),
                        QPointF(
                            5,
                            2,
                        ),
                        QPointF(
                            2,
                            2,
                        ),
                    ],
                )
            else:
                painter.drawRect(
                    QRectF(
                        -5,
                        -5,
                        10,
                        10,
                    ),
                )
        painter.end()


# 顶栏持有标题栏，窗口控制操作交给所属主窗口。
class TopBar(QWidget):
    # 左侧显示应用图标和菜单，右侧保留窗口控制按钮。
    def __init__(self, window: QWidget) -> None:
        super().__init__(parent=window)

        logo = QLabel()
        logo.setFixedWidth(35)
        logo.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._update_logo(logo=logo)
        title_bar = TitleBar(parent=self)
        min_button = _WindowButton(
            control="minimizeButton",
            action=window.showMinimized,
        )
        maximize_button = _WindowButton(
            control="maximizeButton",
            action=self._toggle_maximize,
        )
        close_button = _WindowButton(
            control="closeButton",
            action=window.close,
        )

        bar = QHBoxLayout(self)
        bar.setContentsMargins(
            0,
            0,
            0,
            0,
        )
        bar.setSpacing(0)
        bar.addWidget(logo)
        bar.addWidget(
            title_bar,
            stretch=1,
            alignment=Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter,
        )
        bar.addWidget(min_button)
        bar.addWidget(maximize_button)
        bar.addWidget(close_button)

        self._logo = logo
        self.title_bar = title_bar

    # 排除图标、菜单和窗口按钮传递过来的鼠标事件。
    def _is_blank_click(self, event: QMouseEvent) -> bool:
        return (
            event.button() == Qt.MouseButton.LeftButton
            and self.childAt(event.position().toPoint()) is None
        )

    # 左键按下顶栏空白处时，由系统接管窗口拖动。
    @override
    def mousePressEvent(self, event: QMouseEvent) -> None:
        if self._is_blank_click(event=event):
            self.window().windowHandle().startSystemMove()

    # 双击空白处与最大化按钮共用同一操作。
    @override
    def mouseDoubleClickEvent(self, event: QMouseEvent) -> None:
        if self._is_blank_click(event=event):
            self._toggle_maximize()

    # 根据窗口当前状态切换最大化与还原。
    def _toggle_maximize(self) -> None:
        window = self.window()
        if window.isMaximized():
            window.showNormal()
        else:
            window.showMaximized()

    # 切换主题时同步更新单色图标。
    @override
    def changeEvent(self, event: QEvent) -> None:
        super().changeEvent(event)
        if event.type() == QEvent.Type.PaletteChange:
            self._update_logo(logo=self._logo)

    # 保留图标透明度并按当前主题着色。
    def _update_logo(self, logo: QLabel) -> None:
        pixmap = QIcon(str(object=RESOURCE_ROOT / "assets/icons/icon.svg")).pixmap(
            16,
            16,
        )
        painter = QPainter(pixmap)
        painter.setCompositionMode(QPainter.CompositionMode.CompositionMode_SourceIn)
        painter.fillRect(
            pixmap.rect(),
            self.palette().windowText(),
        )
        painter.end()
        logo.setPixmap(pixmap)
