# PDF Revision Diff

[下载 Windows x64 免安装版](https://github.com/y9295915-pixel/pdf-revision-diff/releases/download/v1.1.0/PDFRevisionDiff-1.1.0-windows-x64.zip) · [示例报告](output/pdf/sample.pdf) · [更新记录](CHANGELOG.md) · [AGPL-3.0](LICENSE)

在本机比较两版 PDF，导出带有增删标记和改动页书签的对照报告。无需上传文档。

![选择旧版和新版 PDF 的桌面窗口](docs/window.png)

## Windows 使用方法

1. 下载 Windows x64 ZIP 并完整解压。双击 PDFRevisionDiff.exe，保留同目录的 _internal 文件夹。程序未签名，可先对照发布页的 SHA256SUMS.txt 核验下载文件。
2. 拖入两份 PDF，或点击左右按钮分别选择文件。也可用 Tab 和空格操作。确认旧版在左、新版在右，必要时点击「交换」。
3. 点击「导出对照 PDF」，使用新文件名保存。打开报告的书签面板即可跳转到改动页。

![左栏红色删除线，右栏绿色下划线，页边短线标记修改行](docs/report.png)

顶栏显示全文计数，两栏显示本页计数。英文单词、数字串、小数、单个汉字和标点各计一个单位，连续高亮可能包含多个单位。

**分享前请检查两版内容，报告会保留已删除的原文。** 仅比较可提取文字，忽略图片、格式和纯空白。纯图像页请先做 OCR。文字跨页匹配，页面按页码并排。多栏、断词、页眉页脚和大幅重排可能影响对照。重复文字多的长文档可能较慢。

## English

Compare two text PDFs locally. Extract the entire Windows x64 archive and run PDFRevisionDiff.exe. The interface is in Chinese. Drop the original on the left and the revision on the right, then use the bottom-right button to save a new file. Red strikeouts show removals, green underlines show additions. Bookmarks point to changed pages. Both versions remain visible. Review before sharing.

## 从源码运行 / Run from source

Windows x64, Python 3.11 with Tkinter. Run these commands in the source directory.

~~~powershell
python -m venv .venv
.venv/Scripts/python -m pip install -r requirements.txt
.venv/Scripts/python diff.py
~~~

也可以双击 start.cmd。要在 Python 里调用，可使用以下接口，返回删除和新增的文字单位数。

~~~python
from diff import export
removed, added = export("old.pdf", "new.pdf", "comparison.pdf")
~~~

## 测试和打包 / Test and build

~~~powershell
.venv/Scripts/python -B test_diff.py
.venv/Scripts/python -B test_gui.py
.venv/Scripts/python -m pip install pyinstaller==6.22.3
.venv/Scripts/python build.py
~~~

## License

PDF Revision Diff is free software under [GNU AGPL version 3 only](LICENSE), without warranty. See [third-party notices and corresponding source](THIRD_PARTY.md). 项目允许使用、修改和商用。分发及提供修改版网络服务时请遵守 AGPL 的相关源码提供义务。

Independent tool inspired by [Stirling-PDF #6531](https://github.com/Stirling-Tools/Stirling-PDF/issues/6531). No affiliation with Stirling-PDF.

## Code signing policy

The v1.1.0 Windows build is unsigned. We are seeking admission to the SignPath Foundation program. Planned attribution upon acceptance: Free code signing provided by [SignPath.io](https://signpath.io/), certificate by [SignPath Foundation](https://signpath.org/). No certificate has been issued for this project yet.

- Author, reviewer of external contributions and release approver: [y9295915-pixel](https://github.com/y9295915-pixel). External changes require review. Release approval is manual and requires MFA.
- Only the project's own executable built from a version tag by GitHub Actions is submitted for signing. Third-party binaries are excluded. See the [release checklist](RELEASING.md).
- Privacy: This application processes documents locally. It does not collect telemetry or send documents or personal information to network services. Signing uses the build artifact, never user documents.
- Uninstall: close the application and delete the extracted folder. Keep exported reports outside that folder.
