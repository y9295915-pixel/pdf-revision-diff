from tempfile import TemporaryDirectory
from pathlib import Path
from diff import export, pdf


def make(path, lines):
    with pdf.open() as doc:
        for line in lines:
            page = doc.new_page()
            page.insert_text((40, 60), line, fontsize=18)
            if line:
                page.insert_text((40, 98), "修订前" if "red" in line else "修订后", fontname="china-s", fontsize=18)
        doc.save(path)


with TemporaryDirectory() as folder:
    a, b, c = [Path(folder)/name for name in ("a.pdf", "b.pdf", "diff.pdf")]
    make(a, ["The red book"])
    make(b, ["The blue book"])
    assert export(a, b, c) == [2, 2]
    with pdf.open(c) as doc:
        highlights = [d for d in doc[0].get_drawings() if d["type"] == "f" and 0 < d["fill_opacity"] < 1]
        assert len(doc) == 1 and len(highlights) == 4
        assert "blue" in doc[0].get_text() and "red" in doc[0].get_text()
        if __name__ == "__main__" and __import__("sys").argv[1:] == ["--preview"]:
            doc[0].get_pixmap(clip=pdf.Rect(0,0,1240,200)).save("preview.png")
    original = a.read_bytes()
    for bad, dest in [(a, a), (a, c), (a, c.with_suffix(".txt"))]:
        try:
            export(a, bad, dest)
        except ValueError:
            pass
        else:
            raise AssertionError(dest)
    assert a.read_bytes() == original
    c.unlink()
    make(b, ["", "The red book"])
    assert export(a, b, c) == [0, 0]
    with pdf.open(c) as doc:
        assert not doc.get_toc() and len(doc) == 2
    c.unlink()
    make(a, ["Unchanged", "Mean 3.2"])
    make(b, ["Unchanged", "Mean 4.1"])
    assert export(a, b, c) == [1, 1]
    with pdf.open(c) as doc:
        assert [row[2] for row in doc.get_toc()] == [2]
        assert "Mean 4.1" in doc[1].get_text()
    c.unlink()
    make(b, [""])
    try:
        export(a, b, c)
    except ValueError:
        assert not c.exists()
    else:
        raise AssertionError("blank accepted")
print("OK")

