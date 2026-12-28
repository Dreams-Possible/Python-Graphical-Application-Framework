# Python Graphical Application Framework

基于 Python 和 PySide6（Qt 6）的桌面应用框架，内置主题、多语言、配置和日志管理。

## 界面预览

应用启动后默认显示时钟。通过左侧导航栏可切换到便签或设置。

| 浅色主题 | 深色主题 |
| :---: | :---: |
| ![浅色时钟首页](docs/images/screenshots/light.png) | ![深色时钟首页](docs/images/screenshots/dark.png) |

## 创建自己的应用

在 `version/version.py` 中设置应用名称 `APP_NAME`、应用标识 `APP_ID` 和版本号 `APP_VERSION`。应用名称用于窗口标题和打包文件名。

请为每个应用设置独立的 `APP_ID`。共用标识的应用可能会读写同一目录中的配置和日志。

在 `src/features/` 下创建功能模块，在 `src/main.py` 中初始化模块并指定首页。

## 开发运行

需要 Python 3.12 或更高版本。以下命令均在项目根目录执行。

```bash
python main.py
```

首次启动时，脚本会创建 `.venv/` 虚拟环境并安装 `requirements.txt` 中的依赖。后续启动会检查依赖版本，按需安装。关闭窗口即可退出。

如果只需准备环境，可运行 `python main.py --setup-only`。

## 打包应用

```bash
python scripts/build.py
```

脚本会自动准备环境，使用 PyInstaller 将应用和 `assets/` 中的资源打包到 `dist/` 目录。

## 清理构建产物

```bash
python scripts/clean.py
```

清理 `build/`、`dist/` 和 Python 字节码缓存，保留 `.venv/` 虚拟环境。
