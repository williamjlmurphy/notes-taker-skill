#!/usr/bin/env python3
"""Extract plain text from a document for /notes-taker (stdlib + optional pdftotext).

Supports: .pdf (pdftotext, else pypdf), .pptx, .docx, .txt/.md/.html/.srt/.vtt.
Prints text to stdout, with "--- Slide N ---" / "--- Page N ---" markers so notes
can cite locations. Exit 2 on unsupported/unreadable input.
"""
import html
import re
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET


def _ns_text(xml_bytes: bytes, tag: str) -> str:
    root = ET.fromstring(xml_bytes)
    return "".join(n.text or "" for n in root.iter() if n.tag.endswith(tag))


def pptx(path: Path) -> str:
    with zipfile.ZipFile(path) as z:
        slides = sorted(
            (n for n in z.namelist() if re.fullmatch(r"ppt/slides/slide\d+\.xml", n)),
            key=lambda n: int(re.findall(r"\d+", n)[0]),
        )
        out = []
        for i, n in enumerate(slides, 1):
            root = ET.fromstring(z.read(n))
            paras = []
            for p in root.iter():
                if p.tag.endswith("}p"):
                    t = "".join(r.text or "" for r in p.iter() if r.tag.endswith("}t"))
                    if t.strip():
                        paras.append(t.strip())
            out.append(f"--- Slide {i} ---\n" + "\n".join(paras))
        return "\n\n".join(out)


def docx(path: Path) -> str:
    with zipfile.ZipFile(path) as z:
        root = ET.fromstring(z.read("word/document.xml"))
    paras = []
    for p in root.iter():
        if p.tag.endswith("}p"):
            t = "".join(r.text or "" for r in p.iter() if r.tag.endswith("}t"))
            if t.strip():
                paras.append(t.strip())
    return "\n".join(paras)


def pdf(path: Path) -> str:
    if shutil.which("pdftotext"):
        r = subprocess.run(["pdftotext", "-layout", str(path), "-"], capture_output=True, text=True)
        if r.returncode == 0 and r.stdout.strip():
            return "\n".join(
                f"--- Page {i} ---\n{pg.strip()}" for i, pg in enumerate(r.stdout.split("\f"), 1) if pg.strip()
            )
    try:
        from pypdf import PdfReader  # optional
        return "\n".join(f"--- Page {i} ---\n{p.extract_text() or ''}" for i, p in enumerate(PdfReader(str(path)).pages, 1))
    except ImportError:
        raise SystemExit("No PDF text extractor: install poppler (pdftotext) or `pip install pypdf`. "
                         "Scanned PDFs need OCR and are not supported.")


def main() -> int:
    if len(sys.argv) != 2:
        print("usage: read_doc.py FILE", file=sys.stderr)
        return 2
    p = Path(sys.argv[1]).expanduser()
    if not p.is_file():
        print(f"not a file: {p}", file=sys.stderr)
        return 2
    ext = p.suffix.lower()
    try:
        if ext == ".pdf":
            text = pdf(p)
        elif ext == ".pptx":
            text = pptx(p)
        elif ext == ".docx":
            text = docx(p)
        elif ext in {".txt", ".md", ".srt", ".vtt", ".html", ".htm"}:
            text = p.read_text(errors="replace")
            if ext in {".html", ".htm"}:
                text = html.unescape(re.sub(r"<(script|style).*?</\1>|<[^>]+>", " ", text, flags=re.S))
        else:
            print(f"unsupported document type: {ext}", file=sys.stderr)
            return 2
    except (zipfile.BadZipFile, KeyError, ET.ParseError) as exc:
        print(f"could not read {p.name}: {exc}", file=sys.stderr)
        return 2
    if not text.strip():
        print("no extractable text (scanned/image-only document?)", file=sys.stderr)
        return 2
    print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
