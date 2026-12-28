"""浅色和深色共用控件尺寸，配色参考 VS Code 2026。"""

from string import Template
from typing import override

from PySide6.QtCore import (
    QEvent,
    QObject,
    QRectF,
    Qt,
    Slot,
)
from PySide6.QtGui import (
    QColor,
    QPainter,
    QPalette,
    QPen,
)
from PySide6.QtWidgets import (
    QAbstractSpinBox,
    QApplication,
    QComboBox,
    QMenu,
    QProxyStyle,
    QStyle,
    QStyleOption,
    QStyleOptionComboBox,
    QStyleOptionComplex,
    QStyleOptionSpinBox,
    QWidget,
)

COLORS = {
    "light": {
        "base": "#FFFFFF",
        "surface": "#FAFAFD",
        "menu": "#FAFAFD",
        "text": "#202020",
        "muted": "#606060",
        "border": "#E4E5E6",
        "hover": "#E3E3E5",
        "selection": "#E0EBF8",
        "accent": "#0069CC",
        "on_accent": "#FFFFFF",
        "close": "#C50F1F",
    },
    "dark": {
        "base": "#121314",
        "surface": "#191A1B",
        "menu": "#202122",
        "text": "#BBBEBF",
        "muted": "#8C8C8C",
        "border": "#2A2B2C",
        "hover": "#323233",
        "selection": "#243239",
        "accent": "#48A0C7",
        "on_accent": "#121314",
        "close": "#E81123",
    },
}

STYLE = Template(
    template="""
    QWidget { font-size: 13px; }
    QFrame#floatOverlay { background: rgba(0, 0, 0, 110); }
    QFrame#floatPanel { background: $menu; border-radius: 8px; }
    QToolButton#floatClose:hover { background: $hover; border-radius: 5px; }
    QStackedWidget#floatPages {
        background: $base;
        border-bottom-left-radius: 8px;
        border-bottom-right-radius: 8px;
        padding: 8px;
    }
    QFrame#sidebar[expanded="true"] {
        background: $menu;
        border-top-right-radius: 8px;
        border-bottom-right-radius: 8px;
    }
    QFrame#sidebar QToolButton { border-radius: 5px; }
    QStackedWidget#interfacePages {
        background: $base;
        border: none;
        border-radius: 8px;
        padding: 8px;
    }
    QMenuBar, QToolButton { background: transparent; border: none; }
    QMenuBar::item {
        color: $muted;
        background: transparent;
        padding: 3px 8px;
        border-radius: 5px;
    }
    QMenuBar::item:selected, QMenuBar::item:pressed, QToolButton:hover {
        background: $hover;
        color: $text;
    }
    QToolButton#closeButton:hover { background: $close; }
    QMenu, QToolTip {
        background: $menu;
        color: $text;
        border: 1px solid $border;
        border-radius: 8px;
        padding: 4px;
    }
    QToolTip { border-radius: 5px; }
    QMenu::item { padding: 4px 24px; border-radius: 4px; }
    QMenu::item:selected, QListView::item:selected,
    QTreeView::item:selected, QTableView::item:selected {
        background: $selection;
        color: $text;
    }
    QMenu::separator { height: 1px; margin: 4px; background: $border; }
    QListView::item { padding: 4px; border-radius: 3px; }
    QRadioButton::indicator {
        width: 12px;
        height: 12px;
        border: 1px solid $muted;
        border-radius: 7px;
    }
    QRadioButton::indicator:checked {
        width: 6px;
        height: 6px;
        border: 4px solid $accent;
        background: $base;
    }
    QSlider::groove:horizontal { height: 4px; background: $hover; border-radius: 2px; }
    QSlider::sub-page:horizontal { background: $accent; border-radius: 2px; }
    QSlider::groove:vertical { width: 4px; background: $hover; border-radius: 2px; }
    QSlider::add-page:vertical { background: $accent; border-radius: 2px; }
    QSlider::handle:horizontal { width: 12px; margin: -5px 0; }
    QSlider::handle:vertical { height: 12px; margin: 0 -5px; }
    QSlider::handle {
        background: $base;
        border: 1px solid $accent;
        border-radius: 7px;
    }
    QScrollBar { background: transparent; border: none; }
    QScrollBar:vertical { width: 10px; }
    QScrollBar:horizontal { height: 10px; }
    QScrollBar::handle { background: $muted; border-radius: 3px; margin: 2px; }
    QScrollBar::handle:hover { background: $text; }
    QScrollBar::handle:vertical { min-height: 20px; }
    QScrollBar::handle:horizontal { min-width: 20px; }
    QScrollBar::add-line, QScrollBar::sub-line { width: 0; height: 0; border: none; }
    QScrollBar::add-page, QScrollBar::sub-page { background: transparent; }

    /* 输入框由代理样式绘制，下拉列表独立设置选中背景和圆角。 */
    QComboBox, QAbstractSpinBox { min-height: 28px; }
    QComboBox { combobox-popup: 0; }
    QComboBox > QFrame {
        background: $menu;
        border: 1px solid $border;
        border-radius: 8px;
    }
    QComboBox QAbstractItemView {
        background: $menu;
        color: $text;
        selection-background-color: $selection;
        selection-color: $text;
        padding: 4px;
        border: none;
        border-radius: 7px;
        outline: 0;
    }
    QComboBox QAbstractItemView::item { padding: 6px 10px; border-radius: 4px; }
    QComboBox QAbstractItemView::item:selected {
        background: $selection;
        color: $text;
    }
    QPushButton, QLineEdit, QTextEdit, QPlainTextEdit,
    QListView, QTreeView, QTableView {
        background: $base;
        border: 1px solid $border;
        border-radius: 5px;
        padding: 5px 8px;
    }
    QPushButton { background: $surface; padding: 5px 14px; }
    QPushButton:hover, QTabBar::tab:hover, QToolButton:checked { background: $hover; }
    QPushButton:default { background: $accent; color: $on_accent; }
    QPushButton:pressed, QToolButton:pressed { background: $selection; color: $text; }
    QPushButton:focus, QLineEdit:focus, QTextEdit:focus, QPlainTextEdit:focus,
    QListView:focus, QTreeView:focus, QTableView:focus {
        border-color: $accent;
    }
    QWidget:disabled, QMenu::item:disabled { color: $muted; }
    QPushButton:disabled { background: $surface; }
    QTabWidget::pane, QGroupBox { border: 1px solid $border; border-radius: 5px; }
    QGroupBox { margin-top: 10px; padding-top: 10px; }
    QGroupBox::title {
        subcontrol-origin: margin;
        left: 10px;
        padding: 0 4px;
        background: $base;
    }
    QTableView { padding: 0; }
    QHeaderView { border: none; padding: 0; }
    QTableCornerButton::section { background: $surface; border: none; }
    QTabBar::tab, QHeaderView::section {
        background: $surface;
        padding: 6px 12px;
        border: none;
    }
    QHeaderView::section { padding: 4px 6px; }
    QTabBar::tab:selected { background: $base; border-top: 2px solid $accent; }
    QProgressBar {
        background: $hover;
        border: none;
        border-radius: 3px;
        text-align: center;
    }
    QProgressBar::chunk { background: $accent; border-radius: 3px; }
    QStatusBar { background: $surface; border-top: 1px solid $border; }
    """,
)


# 只替换 Fusion 的立体绘制，保留原有控件行为和点击区域。
class _FlatStyle(QProxyStyle):
    # 复选框使用纯色底和勾选或半选标记。
    @override
    def drawPrimitive(
        self,
        element: QStyle.PrimitiveElement,
        option: QStyleOption,
        painter: QPainter,
        widget: QWidget | None = None,
    ) -> None:
        if element != QStyle.PrimitiveElement.PE_IndicatorCheckBox:
            super().drawPrimitive(
                element,
                option,
                painter,
                widget=widget,
            )
            return

        palette = option.palette
        checked = option.state & QStyle.StateFlag.State_On
        mixed = option.state & QStyle.StateFlag.State_NoChange
        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        if not option.state & QStyle.StateFlag.State_Enabled:
            painter.setOpacity(0.5)
        border = palette.highlight() if checked or mixed else palette.placeholderText()
        painter.setPen(border.color())
        painter.setBrush(palette.highlight() if checked or mixed else palette.base())
        painter.drawRoundedRect(
            QRectF(option.rect).adjusted(
                0.5,
                0.5,
                -0.5,
                -0.5,
            ),
            3,
            3,
        )
        painter.translate(QRectF(option.rect).center())
        pen = QPen(palette.highlightedText().color())
        pen.setWidthF(1.7)
        pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        painter.setPen(pen)
        if mixed:
            painter.drawLine(
                -3,
                0,
                3,
                0,
            )
        elif checked:
            painter.drawLine(
                -3,
                0,
                -1,
                2,
            )
            painter.drawLine(
                -1,
                2,
                3,
                -3,
            )
        painter.restore()

    # 输入框使用纯色背景，箭头仍按 Fusion 的位置和方向绘制。
    @override
    def drawComplexControl(
        self,
        control: QStyle.ComplexControl,
        option: QStyleOptionComplex,
        painter: QPainter,
        widget: QWidget | None = None,
    ) -> None:
        if widget is None or control not in (
            QStyle.ComplexControl.CC_ComboBox,
            QStyle.ComplexControl.CC_SpinBox,
        ):
            super().drawComplexControl(
                control,
                option,
                painter,
                widget=widget,
            )
            return

        if isinstance(
            option,
            QStyleOptionComboBox | QStyleOptionSpinBox,
        ) and option.frame:
            palette = option.palette
            focused = option.state & QStyle.StateFlag.State_HasFocus
            painter.save()
            painter.setRenderHint(QPainter.RenderHint.Antialiasing)
            border = palette.highlight() if focused else palette.shadow()
            painter.setPen(border.color())
            painter.setBrush(palette.base())
            painter.drawRoundedRect(
                QRectF(option.rect).adjusted(
                    0.5,
                    0.5,
                    -0.5,
                    -0.5,
                ),
                5,
                5,
            )
            painter.restore()

        # 数值到达边界时，保留对应方向的禁用状态。
        def draw_arrow(
            part: QStyle.SubControl,
            arrow: QStyle.PrimitiveElement,
            enabled: bool = True,
        ) -> None:
            if not option.subControls & part:
                return
            indicator = QStyleOption()
            indicator.initFrom(widget)
            indicator.rect = self.subControlRect(
                control,
                option,
                part,
                widget,
            )
            if not enabled:
                indicator.state &= ~QStyle.StateFlag.State_Enabled
            self.drawPrimitive(
                arrow,
                indicator,
                painter,
                widget=widget,
            )

        if control == QStyle.ComplexControl.CC_ComboBox:
            draw_arrow(
                part=QStyle.SubControl.SC_ComboBoxArrow,
                arrow=QStyle.PrimitiveElement.PE_IndicatorArrowDown,
            )
        elif isinstance(
            option,
            QStyleOptionSpinBox,
        ):
            if option.buttonSymbols == QAbstractSpinBox.ButtonSymbols.NoButtons:
                return
            steps = option.stepEnabled
            up = QStyle.PrimitiveElement.PE_IndicatorArrowUp
            down = QStyle.PrimitiveElement.PE_IndicatorArrowDown
            if option.buttonSymbols == QAbstractSpinBox.ButtonSymbols.PlusMinus:
                up = QStyle.PrimitiveElement.PE_IndicatorSpinPlus
                down = QStyle.PrimitiveElement.PE_IndicatorSpinMinus
            draw_arrow(
                part=QStyle.SubControl.SC_SpinBoxUp,
                arrow=up,
                enabled=bool(steps & QAbstractSpinBox.StepEnabledFlag.StepUpEnabled),
            )
            draw_arrow(
                part=QStyle.SubControl.SC_SpinBoxDown,
                arrow=down,
                enabled=bool(steps & QAbstractSpinBox.StepEnabledFlag.StepDownEnabled),
            )


# 应用启动时设置一次控件风格和默认主题。
class Theme(QObject):
    # 设置控件风格并按系统外观初始化主题。
    def __init__(self) -> None:
        super().__init__()
        self._application = QApplication.instance()
        if not isinstance(
            self._application,
            QApplication,
        ):
            return
        self._application.setStyle(_FlatStyle("Fusion"))
        self._application.installEventFilter(self)
        self.apply_theme(mode="auto")
        # 等 Qt 完成系统调色板更新后再应用主题。
        self._application.styleHints().colorSchemeChanged.connect(
            self._on_color_scheme_changed,
            type=Qt.ConnectionType.QueuedConnection,
        )

    # 手动选择的主题不随系统外观变化。
    @Slot()
    def _on_color_scheme_changed(self) -> None:
        if self._mode == "auto":
            self.apply_theme(mode="auto")

    # 系统未提供外观信息时使用浅色主题。
    def _auto(self) -> str:
        scheme = QApplication.styleHints().colorScheme()
        if scheme == Qt.ColorScheme.Dark:
            return "dark"
        elif scheme == Qt.ColorScheme.Light:
            return "light"
        else:
            return "light"

    # 在弹出窗口首次应用样式时启用透明角，避免系统矩形阴影露出。
    @override
    def eventFilter(
        self,
        watched: QObject,
        event: QEvent,
    ) -> bool:
        if event.type() != QEvent.Type.Polish or not isinstance(
            watched,
            QWidget,
        ):
            return False
        kind = watched.windowType()
        if kind == Qt.WindowType.Popup:
            is_menu = isinstance(
                watched,
                QMenu,
            )
            is_dropdown = isinstance(
                watched.parentWidget(),
                QComboBox,
            )
            if not is_menu and not is_dropdown:
                return False
        elif kind != Qt.WindowType.ToolTip:
            return False
        watched.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        watched.setWindowFlags(
            watched.windowFlags()
            | Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.NoDropShadowWindowHint,
        )
        return False

    # 调色板覆盖原生控件，样式表统一间距、边框和交互状态。
    def apply_theme(self, mode: str) -> None:
        if not isinstance(
            self._application,
            QApplication,
        ):
            return
        self._mode = mode
        if mode == "auto":
            mode = self._auto()
        colors = COLORS[mode]
        palette = QPalette()
        for (
            role,
            key,
        ) in {
            "Window": "surface",
            "Base": "base",
            "AlternateBase": "surface",
            "Button": "surface",
            "WindowText": "text",
            "Text": "text",
            "ButtonText": "text",
            "PlaceholderText": "muted",
            "Highlight": "accent",
            "HighlightedText": "on_accent",
            "Link": "accent",
            "Accent": "accent",
            "Mid": "muted",
            "Dark": "muted",
            "Light": "surface",
            "Shadow": "border",
        }.items():
            palette.setColor(
                QPalette.ColorRole[role],
                QColor(colors[key]),
            )
        self._application.setPalette(palette)
        self._application.setStyleSheet(STYLE.substitute(colors))
