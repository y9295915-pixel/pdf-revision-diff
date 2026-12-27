from tempfile import TemporaryDirectory
from pathlib import Path
from unittest.mock import patch
from time import monotonic
import tkinter as tk
from gui import window
from diff import export, pdf


def buttons(parent):
    for child in parent.winfo_children():
        if isinstance(child, tk.Button):
            yield child
        yield from buttons(child)


def drop(widget, *files):
    callback = widget.tk.call("bind", str(widget), "<<Drop>>").split()[0]
    args = [""] * len(widget._subst_format_dnd)
    args[7] = widget.tk.call("format", "%s", tuple(map(str, files)))
    args[15] = str(widget)
    return widget.tk.call(callback, *args)


with TemporaryDirectory() as temp:
    a, b, out = [Path(temp)/name for name in ("Paper draft.pdf", "论文 修订.pdf", "result.pdf")]
    for path, line in [(a, "old"), (b, "new")]:
        with pdf.open() as doc:
            doc.new_page().insert_text((40, 60), line)
            doc.save(path)
    root = window(export)
    root.update()
    left, right, swap, save = buttons(root)
    assert save["state"] == "disabled"
    assert drop(left, out) == "refuse_drop"
    assert drop(left, a, b) == "copy"
    assert left["text"] == a.name and right["text"] == b.name
    swap.invoke()
    assert left["text"] == b.name
    drop(right, b)
    assert save["state"] == "disabled"
    drop(left, a)
    with patch("gui.filedialog.asksaveasfilename", return_value=str(out)), patch("gui.messagebox.showinfo") as done, patch("gui.messagebox.showerror") as error:
        save.invoke()
        end = monotonic()+10
        while not done.called and not error.called and monotonic()<end:
            root.update()
        assert done.called and out.exists(), error.call_args
    root.destroy()
print("GUI OK")
