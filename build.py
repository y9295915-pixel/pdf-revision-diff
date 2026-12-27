"""Build the Windows x64 portable distribution from a clean virtual environment."""
from pathlib import Path
from shutil import copy, make_archive
import subprocess
import sys
import sysconfig

site = Path(sysconfig.get_path("purelib"))
base = Path(sys.base_prefix)
dnd = Path("tkinterdnd2/tkdnd/win-x64")
subprocess.run([sys.executable, "-m", "PyInstaller", "--noconfirm", "--windowed",
                "--onedir", "--noupx", "--name", "PDFRevisionDiff", "--workpath",
                "dist/work", "--specpath", "dist", "--add-data", f"{site/dnd};{dnd}",
                "diff.py"], check=True)
out = Path("dist/PDFRevisionDiff")
licenses = out/"licenses"
licenses.mkdir(exist_ok=True)
for name in ("LICENSE", "THIRD_PARTY.md", "README.md", "CHANGELOG.md"):
    copy(name, out)
copy(base/"LICENSE.txt", licenses/"Python.txt")
copy(base/"tcl/tk8.6/license.terms", licenses/"Tk.txt")
copy(site/"tkinterdnd2-0.7.0.dist-info/licenses/LICENSE", licenses/"tkinterdnd2.txt")
copy(site/"pyinstaller-6.22.3.dist-info/licenses/COPYING.txt", licenses/"PyInstaller.txt")
copy(site/"pymupdf-1.28.2.dist-info/COPYING", licenses/"PyMuPDF.txt")
copy(site/dnd/"tkdnd.tcl", licenses/"tkdnd.tcl")
make_archive("dist/PDFRevisionDiff-1.1.0-windows-x64", "zip", out.parent, out.name)
