"""恢复上次保存的便签，仅在用户点击保存时写入配置。"""

from PySide6.QtCore import Qt
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import (
    QPlainTextEdit,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from src import app
from version import RESOURCE_ROOT


# 使用独立的 notes.json 保存一份纯文本便签。
class Notes(QWidget):
    # 从用户配置恢复正文，切换语言时只更新提示和按钮。
    def __init__(self) -> None:
        super().__init__()
        content = app.app_config.read(
            name="notes",
            key="context",
        )
        editor = QPlainTextEdit()
        editor.setPlainText(str(object=content))
        app.app_i18n.bind(
            widget=editor,
            key="notes.hint",
            setter=editor.setPlaceholderText,
        )
        save = QPushButton()
        save.setDefault(True)
        save.clicked.connect(self._save)
        app.app_i18n.bind(
            widget=save,
            key="notes.save",
            setter=save.setText,
        )

        layout = QVBoxLayout(self)
        layout.addWidget(editor)
        layout.addWidget(
            save,
            alignment=Qt.AlignmentFlag.AlignRight,
        )
        self._editor = editor
        app.app_window.interface.add(
            key="notes.title",
            icon=QIcon(str(object=RESOURCE_ROOT / "assets/icons/notes.svg")),
            widget=self,
            position="top",
        )

    # 保存当前全文，允许用空文本清空便签。
    def _save(self) -> None:
        app.app_config.write(
            name="notes",
            key="context",
            value=self._editor.toPlainText(),
        )
        app.app_log.info("笔记已保存")
