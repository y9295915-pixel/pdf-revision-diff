# PDF Revision Diff · PDF 文字差异

Compare two text PDFs locally and save a side-by-side PDF with highlights and bookmarks. No account or server required.

[查看模拟论文对照样例](output/pdf/sample.pdf) · [下载发布包](https://github.com/y9295915-pixel/pdf-revision-diff/releases/latest)

## Windows 快速开始

1. 下载并解压 ZIP。安装带 Tkinter 的 Python 3.11，确保终端能运行 `python`。
2. 在解压目录打开终端，运行 `python -m pip install -r requirements.txt`。
3. 双击 `start.cmd`，依次选择旧版、新版，再指定一个尚不存在的 PDF 文件名。

To run from source, install Python with Tkinter, run `python -m pip install -r requirements.txt`, then `python diff.py`. Choose the original, revision and a new output filename. Run `python -B test_diff.py` for the self-test. Tested on Windows with Python 3.11 and PyMuPDF 1.28.2.

## 如何阅读

左侧红色删除线标出删除，右侧绿色下划线标出新增。页边短线标出改动行，PDF 书签可跳转至改动页。顶栏统计全文，两栏分别统计本页。英文单词、数字串、小数、单个汉字和标点各算一个单位，连续高亮可能包含多个单位。

## 使用边界

- 比较时跨页匹配文字，展示时按相同页码并排。大幅重排后左右内容可能错位。
- 忽略图片、格式和纯空白变化。纯图像页请先做 OCR。多栏、页眉页脚和断词可能影响结果，重复文字较多的长文档可能较慢。
- 文件在本地处理。导出包含两个版本的页面内容，包括已删除文字。分享前请检查。

The report includes both versions, including deleted text. It compares extractable text only. Review before sharing.

## 项目与依赖

独立工具，灵感来自 [Stirling-PDF #6531](https://github.com/Stirling-Tools/Stirling-PDF/issues/6531)，与 Stirling-PDF 无隶属关系。

[PyMuPDF](https://pymupdf.readthedocs.io/en/latest/about.html) 单独安装，采用 AGPL 或商业许可。此源码包不含该依赖。项目自身尚未指定开源许可证。
