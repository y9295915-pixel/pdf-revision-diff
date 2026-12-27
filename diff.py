import re
from difflib import SequenceMatcher
from pathlib import Path
import pymupdf as pdf


def tokens(doc):
    if not doc.is_pdf or doc.needs_pass:
        raise ValueError("请选择未加密的 PDF 文件。")
    for page in doc:
        if page.rotation:
            page.remove_rotation()
        found = False
        for block in page.get_text("rawdict", flags=pdf.TEXTFLAGS_RAWDICT & ~pdf.TEXT_PRESERVE_IMAGES, sort=True)["blocks"]:
            for line in block.get("lines", []):
                chars = [c for span in line["spans"] for c in span["chars"]]
                text = "".join(c["c"] for c in chars)
                for m in re.finditer(r"\d+\.\d+|[A-Za-z0-9_]+|\S", text):
                    found = True
                    box = pdf.Rect(chars[m.start()]["bbox"])
                    for c in chars[m.start()+1:m.end()]:
                        box |= pdf.Rect(c["bbox"])
                    yield m.group(), page.number, box
        if not found and page.get_image_info():
            raise ValueError(f"{Path(doc.name).name} 第 {page.number+1} 页只有图像，请先做 OCR。")


def export(old, new, target):
    target = Path(target)
    if target.suffix.lower() != ".pdf" or target.exists():
        raise ValueError("请使用尚不存在的 PDF 文件名，避免覆盖原件。")
    with pdf.open(old) as a, pdf.open(new) as b, pdf.open() as out:
        left, right = list(tokens(a)), list(tokens(b))
        if not left or not right:
            raise ValueError("两份 PDF 都需要有可提取的文字。")
        diff = SequenceMatcher(None, [t[0] for t in left], [t[0] for t in right], autojunk=False)
        marks = [{}, {}]
        for tag, i, j, k, l in diff.get_opcodes():
            if tag != "equal":
                for side, changed in enumerate((left[i:j], right[k:l])):
                    for _, number, rect in changed:
                        marks[side].setdefault(number, []).append(rect)
        counts = [sum(map(len, group.values())) for group in marks]
        pages = max(len(a), len(b))
        bookmarks = []
        for n in range(pages):
            removed, added = (len(group.get(n, [])) for group in marks)
            if removed or added:
                bookmarks.append([1, f"Page {n+1}    -{removed}    +{added}", n+1])
            page = out.new_page(width=1240, height=948)
            ink, red, green = (.10,.17,.25), (.71,.13,.18), (0,.41,.31)
            page.draw_rect((0,0,1240,50), color=None, fill=(.94,.96,.98))
            page.insert_text((24,32), "Text comparison", fontname="hebo", fontsize=20, color=ink)
            page.insert_text((235,31), f"Page {n+1} of {pages}", fontsize=14, color=ink)
            page.insert_text((650,31), "Document totals (text units)", fontsize=14, color=ink)
            page.draw_line((620,62),(620,930),color=(.78,.82,.86))
            for side, (doc, title, color) in enumerate(((a, "Original", red), (b, "Revision", green))):
                x = 20 + side*610
                action = "Added" if side else "Removed"
                page.insert_text((870+side*180,31), f"{action}   {counts[side]}", fontname="hebo", fontsize=15, color=color)
                page.insert_text((x+4,78), title, fontname="hebo", fontsize=16, color=ink)
                label = f"{action} on this page    {len(marks[side].get(n, []))}" if n < len(doc) else "No corresponding page"
                page.insert_text((x+120,78), label, fontsize=13, color=color)
                if n >= len(doc):
                    continue
                source = doc[n]
                scale = min(590/source.rect.width, 840/source.rect.height)
                area = pdf.Rect(x, 92, x+scale*source.rect.width, 92+scale*source.rect.height)
                page.show_pdf_page(area, doc, n)
                matrix = source.rect.torect(area)
                runs = []
                for box in marks[side].get(n, []):
                    rect = box*matrix
                    if runs and abs(rect.y0-runs[-1].y0)<.5 and 0 <= rect.x0-runs[-1].x1 < rect.height*.35:
                        runs[-1] |= rect
                    else:
                        runs.append(rect)
                for rect in runs:
                    page.draw_rect(rect, color=None, fill=color, fill_opacity=.21)
                    y = rect.y0 + rect.height*(.89 if side else .52)
                    page.draw_line((rect.x0,y),(rect.x1,y),color=color,width=.85)
                    page.draw_line((x-6,rect.y0),(x-6,rect.y1),color=color,width=3)
        out.set_toc(bookmarks)
        data = out.tobytes(garbage=4, deflate=True)
    with target.open("xb") as dest:
        dest.write(data)
    return counts


if __name__ == "__main__":
    import tkinter as tk
    from tkinter import filedialog, messagebox
    root = tk.Tk()
    root.withdraw()
    files = []
    for title in ("选择旧版 PDF", "选择新版 PDF"):
        path = filedialog.askopenfilename(title=title, filetypes=[("PDF", "*.pdf")])
        if not path:
            raise SystemExit
        files.append(path)
    target = filedialog.asksaveasfilename(title="另存差异 PDF（请用新文件名）", initialfile="diff.pdf", defaultextension=".pdf", confirmoverwrite=False)
    if target:
        try:
            removed, added = export(*files, target)
        except Exception as exc:
            messagebox.showerror("导出失败", str(exc))
        else:
            messagebox.showinfo("文字差异已导出", f"删除 {removed}，新增 {added}（按英文单词、汉字和标点计）。仅比较文字。\n{target}")
