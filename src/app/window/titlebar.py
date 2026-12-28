"""管理标题栏中的菜单栏目和操作。"""

from collections.abc import Callable
from typing import cast

from PySide6.QtGui import QAction
from PySide6.QtWidgets import (
    QMenu,
    QMenuBar,
    QWidget,
)

from src import app


# 按栏目名称组织操作，同名操作按注册顺序保留。
class TitleBar(QMenuBar):
    # 将菜单保留在应用窗口内。
    def __init__(self, parent: QWidget) -> None:
        super().__init__(parent=parent)
        self.setNativeMenuBar(False)
        self._groups: dict[
            str,
            QAction,
        ] = {}

    # 同名栏目只创建一次，每次调用都追加一个独立操作。
    def add(
        self,
        group: str,
        name: str,
        callback: Callable[
            [],
            object,
        ],
    ) -> None:
        if group not in self._groups:
            menu = self.addMenu("")
            # 保留菜单动作，避免临时引用释放后菜单失效。
            self._groups[group] = menu.menuAction()
            app.app_i18n.bind(
                widget=menu,
                key=group,
                setter=menu.setTitle,
            )
        menu = self._menu(group=group)
        action = menu.addAction(
            "",
            callback,
        )
        action.setObjectName(name)
        app.app_i18n.bind(
            widget=action,
            key=name,
            setter=action.setText,
        )

    # 栏目动作始终指向 QMenu，mypy 要求 cast 使用位置参数。
    def _menu(self, group: str) -> QMenu:
        return cast(
            QMenu,
            self._groups[group].menu(),
        )

    # 只删除第一个同名操作，栏目清空后一起移除。
    def delete(
        self,
        group: str,
        name: str,
    ) -> None:
        menu = self._menu(group=group)
        for action in menu.actions():
            if action.objectName() == name:
                menu.removeAction(action)
                action.deleteLater()
                if not menu.actions():
                    self.removeAction(self._groups[group])
                    menu.deleteLater()
                    del self._groups[group]
                return
