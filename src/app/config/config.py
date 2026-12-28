"""从默认配置初始化用户文件，读写仅作用于用户副本。"""

import json
from pathlib import Path
from tempfile import NamedTemporaryFile
from threading import RLock

from PySide6.QtCore import QStandardPaths

from version import RESOURCE_ROOT

CONFIGS = RESOURCE_ROOT / "assets/configs"


# 配置名使用不带 .json 后缀的文件名。
class Config:
    # 启动时补齐用户目录中缺少的默认配置。
    def __init__(self) -> None:
        # 读写期间会再次调用 create，同一线程允许重复加锁。
        self._lock = RLock()
        self._directory = Path(
            QStandardPaths.writableLocation(
                QStandardPaths.StandardLocation.AppLocalDataLocation,
            ),
        ) / "configs"
        self._directory.mkdir(
            parents=True,
            exist_ok=True,
        )
        for path in CONFIGS.glob(pattern="*.json"):
            self.create(name=path.stem)

    # 只接受文件名，避免通过路径访问配置目录以外的文件。
    def exists(self, name: str) -> bool:
        if Path(name).name != name:
            raise ValueError(name)
        return (self._directory / f"{name}.json").is_file()

    # 在目标目录写完并关闭临时文件后再替换，失败时清理临时文件。
    def _atomic_write(
        self,
        path: Path,
        content: bytes,
    ) -> None:
        temp_path = None
        try:
            with NamedTemporaryFile(
                dir=path.parent,
                delete=False,
            ) as temporary:
                temp_path = Path(temporary.name)
                temporary.write(content)
            temp_path.replace(target=path)
        finally:
            if temp_path is not None:
                temp_path.unlink(missing_ok=True)

    # 已有配置原样保留，缺失时复制默认文件。
    def create(self, name: str) -> None:
        with self._lock:
            if self.exists(name=name):
                return
            self._atomic_write(
                path=self._directory / f"{name}.json",
                content=(CONFIGS / f"{name}.json").read_bytes(),
            )

    # 直接读取配置项，键不存在时抛出 KeyError。
    def read(
        self,
        name: str,
        key: str,
    ) -> object:
        with self._lock:
            self.create(name=name)
            path = self._directory / f"{name}.json"
            data = json.loads(s=path.read_text(encoding="utf-8-sig"))
            return data[key]

    # 只更新指定键，保留其他配置项。
    def write(
        self,
        name: str,
        key: str,
        value: object,
    ) -> None:
        with self._lock:
            self.create(name=name)
            path = self._directory / f"{name}.json"
            data = json.loads(s=path.read_text(encoding="utf-8-sig"))
            data[key] = value
            content = json.dumps(
                obj=data,
                ensure_ascii=False,
                indent=4,
            )
            self._atomic_write(
                path=path,
                content=content.encode(encoding="utf-8"),
            )
