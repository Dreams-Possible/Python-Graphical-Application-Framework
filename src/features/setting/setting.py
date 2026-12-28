"""管理主题、语言、应用数据和菜单。"""

from functools import partial

from PySide6.QtCore import (
    QStandardPaths,
    Qt,
    QUrl,
)
from PySide6.QtGui import (
    QDesktopServices,
    QIcon,
)
from PySide6.QtWidgets import (
    QApplication,
    QComboBox,
    QFormLayout,
    QLabel,
    QMessageBox,
    QPushButton,
    QWidget,
)

from src import app
from version import (
    APP_NAME,
    APP_VERSION,
    RESOURCE_ROOT,
)


# 设置页负责恢复并保存应用偏好。
class Setting(QWidget):
    # 先应用已有配置，再连接选择事件，避免启动时回写。
    def __init__(self) -> None:
        super().__init__()
        language = app.app_config.read(
            name="setting",
            key="language",
        )
        theme = app.app_config.read(
            name="setting",
            key="theme",
        )
        app.app_i18n.load(language=str(object=language))
        app.app_theme.apply_theme(mode=str(object=theme))

        # 设置页的文本标签随应用语言同步刷新。
        def create_label(key: str) -> QLabel:
            label = QLabel()
            app.app_i18n.bind(
                widget=label,
                key=key,
                setter=label.setText,
            )
            return label

        title = create_label(key="setting.title")
        title.setStyleSheet("font-size: 22px; font-weight: 600;")
        language_label = create_label(key="setting.language")
        theme_label = create_label(key="setting.theme")
        languages = QComboBox()
        themes = QComboBox()
        open_data = QPushButton()
        app.app_i18n.bind(
            widget=open_data,
            key="setting.data.open",
            setter=open_data.setText,
        )
        open_data.clicked.connect(self._open_data)
        for code in (
            "auto",
            *app.app_i18n.languages(),
        ):
            languages.addItem(
                app.app_i18n.translate(key=f"setting.language.{code}"),
                userData=code,
            )
        for mode in (
            "auto",
            "light",
            "dark",
        ):
            themes.addItem(
                app.app_i18n.translate(key=f"setting.theme.{mode}"),
                userData=mode,
            )
        languages.setCurrentIndex(languages.findData(language))
        themes.setCurrentIndex(themes.findData(theme))
        self._languages = languages
        self._themes = themes
        languages.currentIndexChanged.connect(self._set_language)
        themes.currentIndexChanged.connect(self._set_theme)

        layout = QFormLayout(self)
        layout.setVerticalSpacing(18)
        layout.addRow(title)
        layout.addRow(
            language_label,
            languages,
        )
        layout.addRow(
            theme_label,
            themes,
        )
        layout.addRow(open_data)
        self._register_menus()
        app.app_window.interface.add(
            key="setting.title",
            icon=QIcon(str(object=RESOURCE_ROOT / "assets/icons/setting.svg")),
            widget=self,
            position="bottom",
        )

    # 在系统文件管理器中打开配置和日志所在的目录。
    def _open_data(self) -> None:
        directory = QStandardPaths.writableLocation(
            QStandardPaths.StandardLocation.AppLocalDataLocation,
        )
        url = QUrl.fromLocalFile(directory)
        if not QDesktopServices.openUrl(url):
            QMessageBox.warning(
                self,
                APP_NAME,
                app.app_i18n.translate(key="setting.data.open_failed"),
            )

    # 切换语言时更新自动选项和主题名称，语言名称保留母语写法。
    def _set_language(self) -> None:
        language = self._languages.currentData()
        app.app_i18n.load(language=language)
        self._languages.setItemText(
            0,
            app.app_i18n.translate(key="setting.language.auto"),
        )
        for index in range(self._themes.count()):
            mode = self._themes.itemData(index)
            self._themes.setItemText(
                index,
                app.app_i18n.translate(key=f"setting.theme.{mode}"),
            )
        app.app_config.write(
            name="setting",
            key="language",
            value=language,
        )
        app.app_log.info(f"语言已更新为 {language}")

    # 保存稳定的主题标识，不保存翻译后的显示文字。
    def _set_theme(self) -> None:
        mode = self._themes.currentData()
        app.app_theme.apply_theme(mode=mode)
        app.app_config.write(
            name="setting",
            key="theme",
            value=mode,
        )
        app.app_log.info(f"主题已更新为 {mode}")

    # 文件菜单提供退出，帮助菜单提供应用信息和 Qt 信息。
    def _register_menus(self) -> None:
        window = app.app_window
        about = QLabel(text=f"{APP_NAME} {APP_VERSION}")
        about.setAlignment(Qt.AlignmentFlag.AlignCenter)
        window.float.add(
            key="setting.menu.about",
            widget=about,
        )
        title_bar = window.topbar.title_bar
        title_bar.add(
            group="setting.menu.file",
            name="setting.menu.exit",
            callback=window.close,
        )
        title_bar.add(
            group="setting.menu.help",
            name="setting.menu.about",
            callback=partial(
                window.float.activate,
                key="setting.menu.about",
            ),
        )
        title_bar.add(
            group="setting.menu.help",
            name="setting.menu.about_qt",
            callback=QApplication.aboutQt,
        )
