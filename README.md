# NCM 转换工具

这是一个将网易云音乐 `.ncm` 文件转换为可播放音频（例如 `mp3` 或 `flac`）的 Python 工具。

## 安装

```bash
pip install -r requirements.txt
```

## 用法

```bash
python ncm_converter.py input.ncm
```

如果不指定输出文件，工具会根据嵌入的音频格式生成对应扩展名。

也可以指定输出路径：

```bash
python ncm_converter.py input.ncm output.mp3
```

## 注意

- 该脚本基于 NCM 文件的常见解密算法。
- 如果你的环境没有 `pycryptodome`，请先安装：

```bash
pip install pycryptodome
```

## 可视化 GUI

你也可以直接运行可视化版本：

```bash
python ncm_converter_gui.py
```

## 常见错误

- 如果出现 `Not a valid NCM file`，说明输入文件不是标准的网易云 `.ncm` 文件。
- 请确认文件来自网易云客户端导出的 `.ncm` 文件，而不是把普通音频文件重命名为 `.ncm`。
- 如果转换后的文件格式损坏（例如 MP3 无法播放），工具已修复此问题，现在会正确添加 ID3 标签和跳过损坏的前缀数据。
- 如果你想诊断问题，可以使用检查模式：

```bash
python ncm_converter.py --inspect input.ncm
```

- 对于 MP3 类 NCM 文件，工具现在会自动跳过解密后音频流前面的非音频前缀，避免生成无法播放的文件。
## 生成 Windows 可执行文件

如果想把可视化工具打包为单文件 exe，可以使用 PyInstaller：

```bash
pip install pyinstaller
pyinstaller --onefile --windowed ncm_converter_gui.py
```

生成结果会在 `dist\ncm_converter_gui.exe`。
