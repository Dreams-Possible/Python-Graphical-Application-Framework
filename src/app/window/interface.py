"""侧边栏覆盖展开，应用页面始终保留原有位置和尺寸。"""

from functools import partial
from typing import (
    Literal,
    override,
)

from PySide6.QtCore import (
    QAbstractAnimation,
    QEasingCurve,
    QEvent,
    QObject,
    QParallelAnimationGroup,
    QPoint,
    QPropertyAnimation,
    QRect,
    QRectF,
    QSize,
    Qt,
    QVariantAnimation,
)
from PySide6.QtGui import (
    QIcon,
    QMouseEvent,
    QPainter,
    QPaintEvent,
)
from PySide6.QtWidgets import (
    QApplication,
    QFrame,
    QGraphicsOpacityEffect,
    QGridLayout,
    QSizePolicy,
    QStackedWidget,
    QStyle,
    QStyleOptionToolButton,
    QStylePainter,
    QToolButton,
    QVBoxLayout,
    QWidget,
)

from src import app
from version import RESOURCE_ROOT

SIDEBAR_WIDTH = 48
EXPANDED_WIDTH = 240


# 统一侧栏按钮的尺寸和圆角，颜色由应用主题提供。
class _Button(QToolButton):
    # 保留原图，每次换色都从原图生成。
    def __init__(self, icon: QIcon) -> None:
        super().__init__()
        self._icon = icon
        self.setFixedHeight(40)
        # Qt 仅支持位置传参。水平方向跟随侧栏宽度，垂直方向固定高度。
        self.setSizePolicy(
            QSizePolicy.Policy.Ignored,
            QSizePolicy.Policy.Fixed,
        )
        self.setIconSize(
            QSize(
                20,
                20,
            ),
        )
        self.update_icon()

    # 收起时用悬停提示，展开时在图标右侧显示同一份文案。
    def set_label(self, text: str) -> None:
        self.setToolTip(text)
        self.update()

    # 切换主题时同步更新按钮图标。
    @override
    def changeEvent(self, event: QEvent) -> None:
        super().changeEvent(event)
        if event.type() == QEvent.Type.PaletteChange:
            self.update_icon()

    # 由 Qt 绘制按钮背景，图标始终位于左侧 40 像素的中心。
    @override
    def paintEvent(self, event: QPaintEvent) -> None:
        option = QStyleOptionToolButton()
        self.initStyleOption(option)
        option.icon = QIcon()
        painter = QStylePainter(self)
        painter.drawComplexControl(
            QStyle.ComplexControl.CC_ToolButton,
            option,
        )
        self.icon().paint(
            painter,
            10,
            10,
            20,
            20,
        )
        if self.width() > 56:
            painter.setPen(self.palette().windowText().color())
            painter.drawText(
                QRect(
                    48,
                    0,
                    self.width() - 56,
                    40,
                ),
                Qt.AlignmentFlag.AlignVCenter,
                self.toolTip(),
            )
        painter.end()

    # 保留透明轮廓，使用当前主题的文字颜色。
    def update_icon(self) -> None:
        pixmap = self._icon.pixmap(self.iconSize())
        painter = QPainter(pixmap)
        painter.setCompositionMode(QPainter.CompositionMode.CompositionMode_SourceIn)
        painter.fillRect(
            pixmap.rect(),
            self.palette().windowText(),
        )
        painter.end()
        self.setIcon(QIcon(pixmap))


# 按半宽绘制半圆端点，避免样式表将小数半径取整。
class _Indicator(QWidget):
    @override
    def paintEvent(self, event: QPaintEvent) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(self.palette().highlight())
        radius = self.width() / 2
        painter.drawRoundedRect(
            QRectF(self.rect()),
            radius,
            radius,
        )
        painter.end()


# 注册方提供唯一翻译键、图标、页面和侧栏位置。
class Interface(QWidget):
    # 两组之间的弹性空间将下组推到侧栏底部。
    def __init__(self) -> None:
        super().__init__()
        sidebar = QFrame()
        sidebar.setObjectName("sidebar")
        sidebar.setFixedWidth(SIDEBAR_WIDTH)
        toggle = _Button(
            icon=QIcon(str(object=RESOURCE_ROOT / "assets/icons/menu.svg")),
        )
        toggle.setFixedWidth(40)
        toggle.setCheckable(True)
        toggle.toggled.connect(self._set_expanded)

        # 只改变侧栏宽度，保留图标和右侧页面的位置。
        animation = QVariantAnimation(parent=self)
        animation.setDuration(180)
        animation.setStartValue(SIDEBAR_WIDTH)
        animation.setEndValue(EXPANDED_WIDTH)
        animation.setEasingCurve(QEasingCurve.Type.InOutCubic)
        animation.valueChanged.connect(sidebar.setFixedWidth)
        animation.finished.connect(self._update_sidebar_style)

        pages = QStackedWidget()
        pages.setObjectName("interfacePages")
        # Qt 自动显示第一项，预留空白页直到调用方显式激活应用。
        pages.addWidget(QWidget())

        # 指示条独立于按钮，页面淡入不改变业务控件的样式。
        indicator = _Indicator(parent=sidebar)
        indicator.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        indicator.setFixedSize(
            3,
            16,
        )
        indicator.hide()
        fade = QGraphicsOpacityEffect(parent=pages)
        fade.setOpacity(1.0)
        pages.setGraphicsEffect(fade)

        # Qt 同步驱动指示条位置和页面透明度。
        transition = QParallelAnimationGroup(parent=self)
        slide = QPropertyAnimation(
            indicator,
            b"pos",
        )
        fade_in = QPropertyAnimation(
            fade,
            b"opacity",
        )
        fade_in.setStartValue(0.0)
        fade_in.setEndValue(1.0)
        for effect in (
            slide,
            fade_in,
        ):
            effect.setDuration(160)
            effect.setEasingCurve(QEasingCurve.Type.InOutCubic)
            transition.addAnimation(effect)

        top = QVBoxLayout()
        bottom = QVBoxLayout()
        column = QVBoxLayout(sidebar)
        column.setContentsMargins(
            4,
            4,
            4,
            4,
        )
        column.setSpacing(4)
        column.addWidget(toggle)
        column.addLayout(top)
        column.addStretch()
        column.addLayout(bottom)

        # 页面只占第二列，侧栏横跨两列并靠左覆盖页面。
        layout = QGridLayout(parent=self)
        layout.setContentsMargins(
            0,
            0,
            4,
            4,
        )
        layout.setSpacing(0)
        layout.setColumnMinimumWidth(
            0,
            SIDEBAR_WIDTH,
        )
        layout.setColumnStretch(
            1,
            1,
        )
        layout.addWidget(
            pages,
            0,
            1,
        )
        layout.addWidget(
            sidebar,
            0,
            0,
            1,
            2,
            alignment=Qt.AlignmentFlag.AlignLeft,
        )

        self._sidebar = sidebar
        self._animation = animation
        self._toggle = toggle
        self._pages = pages
        self._indicator = indicator
        self._fade = fade
        self._slide = slide
        self._transition = transition
        self._active: _Button | None = None
        self._groups = {
            "top": top,
            "bottom": bottom,
        }
        self._entries: dict[
            str,
            tuple[
                _Button,
                QWidget,
            ],
        ] = {}

    # 途中切换方向时沿用当前进度，避免宽度跳回起点。
    def _set_expanded(self, expanded: bool) -> None:
        application = QApplication.instance()
        if not application:
            return
        if expanded:
            self._update_sidebar_style()
            application.installEventFilter(self)
            self._animation.setDirection(QAbstractAnimation.Direction.Forward)
        else:
            application.removeEventFilter(self)
            self._animation.setDirection(QAbstractAnimation.Direction.Backward)
        if self._animation.state() == QAbstractAnimation.State.Stopped:
            self._animation.start()

    # 展开前启用浮层背景，完全收起后再移除。
    def _update_sidebar_style(self) -> None:
        self._sidebar.setProperty(
            "expanded",
            self._toggle.isChecked(),
        )
        self._sidebar.style().polish(self._sidebar)

    # 布局变化时跟随当前按钮，侧栏外的点击继续交给原控件。
    @override
    def eventFilter(
        self,
        watched: QObject,
        event: QEvent,
    ) -> bool:
        if watched is self._active and event.type() in (
            QEvent.Type.Move,
            QEvent.Type.Resize,
        ):
            target = self._indicator_position(button=watched)
            if self._transition.state() == QAbstractAnimation.State.Stopped:
                self._indicator.move(target)
            else:
                self._slide.setEndValue(target)
        if (
            event.type() == QEvent.Type.MouseButtonPress
            and isinstance(
                event,
                QMouseEvent,
            )
            and not self._sidebar.rect().contains(
                self._sidebar.mapFromGlobal(event.globalPosition().toPoint()),
            )
        ):
            self._toggle.setChecked(False)
        return False

    # 注册导航按钮和页面，不改变当前选择。
    def add(
        self,
        key: str,
        icon: QIcon,
        widget: QWidget,
        position: Literal[
            "top",
            "bottom",
        ],
    ) -> None:
        button = _Button(icon=icon)
        button.setCheckable(True)
        button.setAutoExclusive(True)
        button.clicked.connect(
            partial(
                self.activate,
                key=key,
            ),
        )
        app.app_i18n.bind(
            widget=button,
            key=key,
            setter=button.set_label,
        )
        self._groups[position].addWidget(button)
        self._pages.addWidget(widget)
        self._entries[key] = (
            button,
            widget,
        )

    # 点击导航按钮和外部调用共用同一切换入口。
    def activate(self, key: str) -> None:
        (
            button,
            widget,
        ) = self._entries[key]
        if button is self._active:
            return
        self._transition.stop()
        if self._active is not None:
            self._active.removeEventFilter(self)
        self._active = button
        button.installEventFilter(self)
        button.setChecked(True)
        self._pages.setCurrentWidget(widget)
        self._indicator.raise_()
        target = self._indicator_position(button=button)
        if self._indicator.isHidden() or not self.isVisible():
            self._indicator.move(target)
            self._indicator.show()
            self._fade.setOpacity(1.0)
            return
        self._slide.setStartValue(self._indicator.pos())
        self._slide.setEndValue(target)
        self._transition.start()

    # 按按钮和指示条的实际尺寸计算靠左、垂直居中的位置。
    def _indicator_position(self, button: _Button) -> QPoint:
        return QStyle.alignedRect(
            self.layoutDirection(),
            Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter,
            self._indicator.size(),
            button.geometry(),
        ).topLeft()

    # 注销当前页时优先激活剩余的第一个应用，全部注销后回到空白页。
    def delete(self, key: str) -> None:
        (
            button,
            widget,
        ) = self._entries.pop(key)
        if button is self._active:
            if self._entries:
                self.activate(key=next(iter(self._entries)))
            else:
                self._transition.stop()
                self._active = None
                self._indicator.hide()
                self._fade.setOpacity(1.0)
        button.hide()
        button.deleteLater()
        self._pages.removeWidget(widget)
        widget.deleteLater()
