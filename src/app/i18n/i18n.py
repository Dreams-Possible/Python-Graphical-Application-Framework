"""从语言目录加载文案，通过 Qt 信号更新已绑定的控件。"""

import json
from collections.abc import Callable

from PySide6.QtCore import (
    QCoreApplication,
    QLibraryInfo,
    QLocale,
    QObject,
    QTranslator,
    Signal,
    Slot,
)

from version import RESOURCE_ROOT

LOCALES = RESOURCE_ROOT / "assets/locales"
_Setter = Callable[
    [str],
    None,
]


# 在 QApplication 创建后初始化语言资源。
class I18n(QObject):
    changed = Signal()

    # 创建可复用的 Qt 翻译器并按系统偏好加载文案。
    def __init__(self) -> None:
        super().__init__()
        self._translator = QTranslator(parent=self)
        self._qt_translations = QLibraryInfo.path(
            QLibraryInfo.LibraryPath.TranslationsPath,
        )
        self.load(language="auto")

    # 按系统偏好顺序匹配语言包，没有匹配项时使用英文。
    def _auto(self) -> str:
        available = self.languages()
        for code in QLocale.system().uiLanguages():
            if code in available:
                return code
        return "en-US"

    # 每个直接子目录代表一种语言。
    def languages(self) -> list[str]:
        return sorted(path.name for path in LOCALES.iterdir() if path.is_dir())

    # 加载指定语言并通知已绑定的控件。
    def load(self, language: str) -> None:
        if language == "auto":
            language = self._auto()
        elif language not in self.languages():
            raise ValueError(language)
        # 模块名作为键前缀，全部校验通过后再切换语言。
        texts: dict[
            str,
            str,
        ] = {}
        for path in (LOCALES / language).glob(pattern="*.json"):
            module = json.loads(s=path.read_text(encoding="utf-8-sig"))
            if not isinstance(
                module,
                dict,
            ):
                raise ValueError(path)
            for (
                key,
                text,
            ) in module.items():
                if not key.startswith(f"{path.stem}.") or not isinstance(
                    text,
                    str,
                ):
                    raise ValueError(path)
                texts[key] = text
        self._texts = texts

        # 系统对话框中的标准按钮等使用 Qt 自带的语言包。
        QCoreApplication.removeTranslator(self._translator)
        if self._translator.load(
            QLocale(language),
            "qtbase",
            prefix="_",
            directory=self._qt_translations,
        ):
            QCoreApplication.installTranslator(self._translator)

        self.changed.emit()

    # 查询应用文案，缺失时返回键名。
    def translate(self, key: str) -> str:
        return self._texts.get(
            key,
            key,
        )

    # 注册时立即显示当前文案，后续切换语言时原地更新。
    def bind(
        self,
        widget: QObject,
        key: str,
        setter: _Setter,
    ) -> None:
        binding = _Binding(
            widget=widget,
            i18n=self,
            key=key,
            setter=setter,
        )
        self.changed.connect(binding.refresh)
        binding.refresh()


# 绑定由控件持有，控件销毁时 Qt 自动断开信号。
class _Binding(QObject):
    # 保存翻译键和更新方法，绑定随目标对象一起销毁。
    def __init__(
        self,
        widget: QObject,
        i18n: I18n,
        key: str,
        setter: _Setter,
    ) -> None:
        super().__init__(parent=widget)
        self._i18n = i18n
        self._key = key
        self._setter = setter

    # 将翻译结果交给调用方指定的更新方法。
    @Slot()
    def refresh(self) -> None:
        self._setter(self._i18n.translate(key=self._key))
