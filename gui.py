from pathlib import Path
from version import VERSION
import tkinter as tk
from tkinter import filedialog, messagebox
from concurrent.futures import ThreadPoolExecutor
from tkinterdnd2 import TkinterDnD, DND_FILES, COPY, REFUSE_DROP


def window(export):
    root = TkinterDnD.Tk()
    root.title("PDF Revision Diff")
    root.resizable(False, False)
    root.configure(bg="#f1f5f9")
    root.option_add("*Font", "{Microsoft YaHei UI} 10")
    ink, muted, blue = "#102942", "#465e73", "#145bc3"
    paths = [None, None]
    slots = []
    busy = False

    def refresh():
        for i, button in enumerate(slots):
            name = paths[i].name if paths[i] else "点击选择或拖入 PDF"
            button.config(text=name if len(name)<23 else name[:10]+"…"+name[-11:],
                          state="disabled" if busy else "normal")
        ready = all(paths) and paths[0] != paths[1]
        save.config(state="normal" if ready and not busy else "disabled")
        swap.config(state="disabled" if busy else "normal")
        if busy:
            status.set("正在比较文字，请稍候…")
        elif all(paths):
            status.set("已就绪，请确认左右顺序。" if ready else "请选择两个不同的文件。")
        else:
            status.set("还需选择一份 PDF。" if any(paths) else "可同时拖入两份 PDF，按需交换顺序。")

    def select(index, files):
        if busy or not files:
            return REFUSE_DROP
        items = [Path(f).resolve() for f in files]
        if len(items)>2 or any(p.suffix.lower() != ".pdf" or not p.is_file() for p in items):
            status.set("请拖入一份或两份本地 PDF 文件。")
            return REFUSE_DROP
        if len(items)==2:
            paths[:] = items
        else:
            paths[index] = items[0]
        refresh()
        return COPY

    def choose(i):
        path = filedialog.askopenfilename(title=("选择旧版", "选择新版")[i], filetypes=[("PDF", "*.pdf")])
        if path:
            select(i, [path])

    def reverse():
        paths.reverse()
        refresh()

    def run():
        nonlocal busy
        target = filedialog.asksaveasfilename(title="另存为新文件", initialfile="comparison.pdf",
                                              defaultextension=".pdf", confirmoverwrite=False)
        if not target:
            return
        busy = True
        refresh()
        worker = ThreadPoolExecutor(max_workers=1)
        job = worker.submit(export, *paths, target)

        def finish():
            nonlocal busy
            if not job.done():
                root.after(100, finish)
                return
            worker.shutdown()
            busy = False
            refresh()
            try:
                removed, added = job.result()
            except Exception as exc:
                messagebox.showerror("导出失败", str(exc))
            else:
                status.set(f"已导出   ·   删除 {removed}   /   新增 {added}")
                messagebox.showinfo("已保存对照 PDF", f"{status.get()}\n{target}\n分享前请检查两版内容。")
        finish()

    def label(parent, text, color, size=10, weight="normal"):
        return tk.Label(parent, text=text, bg=parent["bg"], fg=color,
                        font=("Microsoft YaHei UI", size, weight))

    head = tk.Frame(root, bg=ink, padx=28, pady=19)
    head.pack(fill="x")
    label(head, "PDF Revision Diff", "white", 16, "bold").pack(side="left")
    label(head, f"本地处理    /    v{VERSION}", "#c9dfef").pack(side="right")
    main = tk.Frame(root, bg=root["bg"], padx=28, pady=24)
    main.pack()
    label(main, "比较两份 PDF", ink, 18, "bold").pack(anchor="w")
    label(main, "并排导出文字差异，自动为改动页添加书签。扫描件请先完成 OCR。", muted).pack(anchor="w", pady=(4,18))
    row = tk.Frame(main, bg=main["bg"])
    row.pack(fill="x")
    for i, (title, legend, color) in enumerate([("旧版", "删除线", "#a1273a"), ("新版", "下划线", "#006c55")]):
        card = tk.Frame(row, bg="white", padx=16, pady=16, highlightthickness=1, highlightbackground="#cfdae6")
        card.grid(row=0, column=i*2)
        label(card, title, ink, 12, "bold").grid(row=0, column=0, sticky="w")
        label(card, legend, color).grid(row=0, column=1, sticky="e")
        button = tk.Button(card, width=28, height=3, relief="flat", fg=blue, bg="#eef5ff",
                           cursor="hand2", command=lambda i=i: choose(i))
        button.grid(row=1, column=0, columnspan=2, pady=(12,0))
        slots.append(button)
        for widget in (button, card):
            widget.drop_target_register(DND_FILES)
            widget.dnd_bind("<<Drop>>", lambda e,i=i: select(i, root.tk.splitlist(e.data)))
    swap = tk.Button(row, text="交换", relief="flat", fg=blue, bg=main["bg"], command=reverse)
    swap.grid(row=0, column=1, padx=8)
    foot = tk.Frame(main, bg=main["bg"])
    foot.pack(fill="x", pady=(22,0))
    status = tk.StringVar()
    info = label(foot, "", muted)
    info.config(textvariable=status)
    info.pack(side="left")
    save = tk.Button(foot, text="导出对照 PDF", command=run, relief="flat", bg=blue,
                     fg="white", disabledforeground="#d3def0", padx=20, pady=9)
    save.pack(side="right")
    root.protocol("WM_DELETE_WINDOW", lambda: root.bell() if busy else root.destroy())
    refresh()
    return root
