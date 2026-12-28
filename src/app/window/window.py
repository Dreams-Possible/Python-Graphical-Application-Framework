"""创建无边框主窗口。"""

from typing import override

from PySide6.QtCore import (
    QEvent,
    Qt,
)
from PySide6.QtGui import (
    QIcon,
    QMouseEvent,
    QRegion,
    QResizeEvent,
)
from PySide6.QtWidgets import (
    QStackedLayout,
    QVBoxLayout,
    QWidget,
)

from version import (
    APP_NAME,
    RESOURCE_ROOT,
)

from .float import Float
from .interface import Interface
from .topbar import TopBar

RESIZE_MARGIN = 5


# 透明缩放区域只接收窗口四边和四角的鼠标事件。
class _ResizeBorder(QWidget):
    # 根据鼠标位置组合缩放方向。
    def edges(self, event: QMouseEvent) -> Qt.Edge:
        point = event.position()
        edges = Qt.Edge(0)
        if point.x() < RESIZE_MARGIN:
            edges |= Qt.Edge.LeftEdge
        elif point.x() >= self.width() - RESIZE_MARGIN:
            edges |= Qt.Edge.RightEdge
        if point.y() < RESIZE_MARGIN:
            edges |= Qt.Edge.TopEdge
        elif point.y() >= self.height() - RESIZE_MARGIN:
            edges |= Qt.Edge.BottomEdge
        return edges

    # 鼠标悬停时提示可拖动的方向。
    @override
    def mouseMoveEvent(self, event: QMouseEvent) -> None:
        edges = self.edges(event=event)
        if edges == Qt.Edge.LeftEdge or edges == Qt.Edge.RightEdge:
            self.setCursor(Qt.CursorShape.SizeHorCursor)
        elif edges == Qt.Edge.TopEdge or edges == Qt.Edge.BottomEdge:
            self.setCursor(Qt.CursorShape.SizeVerCursor)
        elif edges == Qt.Edge.TopEdge | Qt.Edge.LeftEdge or (
            edges == Qt.Edge.BottomEdge | Qt.Edge.RightEdge
        ):
            self.setCursor(Qt.CursorShape.SizeFDiagCursor)
        elif edges == Qt.Edge.TopEdge | Qt.Edge.RightEdge or (
            edges == Qt.Edge.BottomEdge | Qt.Edge.LeftEdge
        ):
            self.setCursor(Qt.CursorShape.SizeBDiagCursor)

    # 左键按下后由系统接管拖动。
    @override
    def mousePressEvent(self, event: QMouseEvent) -> None:
        if event.button() == Qt.MouseButton.LeftButton:
            self.window().windowHandle().startSystemResize(self.edges(event=event))


# 主窗口负责整体布局。
class Window(QWidget):
    # 顶栏紧贴窗口上沿，其余空间留给应用内容。
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle(APP_NAME)
        self.setWindowIcon(QIcon(str(object=RESOURCE_ROOT / "assets/icons/icon.svg")))
        self.setWindowFlag(Qt.WindowType.FramelessWindowHint)
        self.resize(
            800,
            500,
        )

        topbar = TopBar(window=self)
        interface = Interface()
        overlay = Float(interface=interface)

        # 主界面与浮窗共享顶栏下方的区域。
        layers = QStackedLayout()
        layers.setStackingMode(QStackedLayout.StackingMode.StackAll)
        layers.addWidget(interface)
        layers.addWidget(overlay)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(
            0,
            0,
            0,
            0,
        )
        layout.setSpacing(0)
        layout.addWidget(topbar)
        layout.addLayout(
            layers,
            stretch=1,
        )

        # 在创建缩放边缘之前固定浮窗层级，避免打开浮窗时遮挡边缘。
        overlay.raise_()
        self._border = _ResizeBorder(parent=self)
        self._border.setMouseTracking(True)

        self.topbar = topbar
        self.interface = interface
        self.float = overlay

    # 最大化或全屏时让出边缘，即使窗口尺寸没有变化。
    @override
    def changeEvent(self, event: QEvent) -> None:
        super().changeEvent(event)
        if event.type() == QEvent.Type.WindowStateChange:
            self._border.setVisible(not self.isMaximized() and not self.isFullScreen())

    # 缩放区域覆盖在布局上方，挖空中间供原控件接收鼠标事件。
    @override
    def resizeEvent(self, event: QResizeEvent) -> None:
        super().resizeEvent(event)
        self._border.setGeometry(self.rect())
        inner = self.rect().adjusted(
            RESIZE_MARGIN,
            RESIZE_MARGIN,
            -RESIZE_MARGIN,
            -RESIZE_MARGIN,
        )
        self._border.setMask(QRegion(self.rect()) - QRegion(inner))
