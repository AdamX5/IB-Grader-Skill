#!/usr/bin/env python3
"""Make exact page copies of an essay for the HTML report's document panel.

    python3 render_pages.py <essay.pdf|.docx|.doc|.odt|.rtf|.txt|.md> <out.json>

Each page becomes an SVG of real text: every letter placed exactly where the file puts it, in the
file's own fonts, with any lines and images on the page. The fonts are taken out of the PDF and
repaired so browsers accept them (the cut-down copies inside PDFs usually lack the letter map and the
OS/2 table that browsers require). If a browser still refuses a font, or the page uses a font the
PDF does not contain, the text falls back to the same font installed on the reader's computer, then
to a look-alike with the same letter widths; because every letter is placed individually, the
layout holds either way. Text is never drawn as an image, so it always shows.

Word-type files are turned into a PDF with LibreOffice first. LibreOffice can only use fonts
installed on this computer; when a font the document names is missing it uses a substitute and the
script says so (stderr and "font_notes").

Needs PyMuPDF and fontTools (pip install pymupdf fonttools) and, for Word-type files, LibreOffice.

Output JSON:
  {"source": file name, "saved": ISO 8601 time the file was last saved,
   "fonts": [{"family", "weight", "style", "ttf": base64}], "font_notes": [...],
   "pages": [{"w": points, "h": points, "svg": "<svg ...>",
              "words": [[x0, y0, x1, y1, "word"], ...]}]}   # word boxes in points from the top left
"""
import base64, datetime, io, json, os, re, shutil, subprocess, sys, tempfile, zipfile

try:
    import pymupdf
    from fontTools.ttLib import TTFont, newTable
    from fontTools.ttLib.tables._c_m_a_p import CmapSubtable
    from fontTools.ttLib.tables.O_S_2f_2 import Panose
    import logging; logging.getLogger("fontTools").setLevel(logging.ERROR)   # subset fonts trip harmless warnings
except ImportError:
    sys.exit("Missing a library. Run: pip install pymupdf fonttools")

WORD_TYPES = {".docx", ".doc", ".odt", ".rtf"}
TEXT_TYPES = {".txt", ".md"}
# LibreOffice's usual stand-ins. Same glyph widths, so the layout holds; the letter shapes differ slightly.
METRIC_TWINS = {"calibri": "Carlito", "cambria": "Caladea", "times new roman": "Liberation Serif",
                "arial": "Liberation Sans", "courier new": "Liberation Mono"}


def to_pdf(path, tmp):
    soffice = shutil.which("soffice") or shutil.which("libreoffice")
    if not soffice:
        sys.exit("LibreOffice is needed to lay out a Word file, and it is not installed. "
                 "Install it, or export the essay to PDF from Word and pass the PDF.")
    r = subprocess.run([soffice, "--headless", "--convert-to", "pdf", "--outdir", tmp, path],
                       capture_output=True, text=True, timeout=180)
    out = os.path.join(tmp, os.path.splitext(os.path.basename(path))[0] + ".pdf")
    if r.returncode or not os.path.exists(out):
        sys.exit(f"LibreOffice could not convert {path}:\n{r.stderr or r.stdout}")
    return out


def text_to_pdf(path, tmp):
    """A typed or pasted essay has no pages of its own: set it on A4, 2.54 cm margins, 12 pt Times,
    double spaced, one paragraph per blank-line-separated block. Times is one of the PDF standard
    fonts, which are never embedded, so the page copy shows it as real text in the reader's Times
    (or a look-alike with the same widths)."""
    raw = open(path, encoding="utf-8", errors="replace").read()
    paras = [re.sub(r"\s+", " ", b).strip() for b in re.split(r"\n\s*\n", raw) if b.strip()]
    if path.lower().endswith(".md"):
        paras = [re.sub(r"^#+\s*|\*\*|__", "", b) for b in paras]
    doc = pymupdf.open()
    W, H, m, size, lead = *pymupdf.paper_size("a4"), 72, 12, 24
    width = lambda t: pymupdf.get_text_length(t, fontname="tiro", fontsize=size)
    page, y = None, None
    def new_page():
        nonlocal page, y
        page, y = doc.new_page(width=W, height=H), m + size
    new_page()
    for para in paras:
        line = ""
        for word in para.split(" "):
            trial = (line + " " + word).strip()
            if width(trial) <= W - 2 * m or not line:
                line = trial; continue
            if y > H - m: new_page()
            page.insert_text((m, y), line, fontname="tiro", fontsize=size); y += lead; line = word
        if line:
            if y > H - m: new_page()
            page.insert_text((m, y), line, fontname="tiro", fontsize=size); y += lead
        y += size  # paragraph gap
    out = os.path.join(tmp, "essay.pdf")
    doc.save(out)
    return out


def iso(dt):
    return dt.astimezone().isoformat(timespec="minutes")


def saved_time(path, ext):
    """When the essay file was last saved: from the document's own metadata if it has it, else the file system."""
    try:
        if ext == ".pdf":
            m = (pymupdf.open(path).metadata or {}).get("modDate") or ""
            g = re.match(r"D:(\d{14})([Zz]|[+-]\d\d'?\d\d'?)?", m)
            if g:
                dt = datetime.datetime.strptime(g.group(1), "%Y%m%d%H%M%S")
                tz = g.group(2)
                if tz and tz.upper() != "Z":
                    sign = 1 if tz[0] == "+" else -1
                    hh, mm = int(tz[1:3]), int(tz.replace("'", "")[3:5] or 0)
                    dt = dt.replace(tzinfo=datetime.timezone(sign * datetime.timedelta(hours=hh, minutes=mm)))
                else:
                    dt = dt.replace(tzinfo=datetime.timezone.utc)
                return iso(dt)
        if ext == ".docx":
            with zipfile.ZipFile(path) as z:
                core = z.read("docProps/core.xml").decode("utf8", "replace")
            g = re.search(r"<dcterms:modified[^>]*>([^<]+)<", core)
            if g:
                return iso(datetime.datetime.fromisoformat(g.group(1).replace("Z", "+00:00")))
    except Exception:
        pass
    return iso(datetime.datetime.fromtimestamp(os.path.getmtime(path), datetime.timezone.utc))


def docx_fonts(path):
    """Font names the text of a .docx actually uses: fonts set on runs, fonts of the styles its paragraphs
    and runs use (following basedOn), and the document default, with theme references resolved."""
    try:
        with zipfile.ZipFile(path) as z:
            rd = lambda n: z.read(n).decode("utf8", "replace") if n in z.namelist() else ""
            body, styles, theme = rd("word/document.xml"), rd("word/styles.xml"), rd("word/theme/theme1.xml")
    except Exception:
        return set()
    th = {k: (re.search(rf"<a:{k}Font>\s*<a:latin typeface=\"([^\"]*)\"", theme) or [None, None])[1] for k in ("minor", "major")}
    def font_of(xml):
        g = re.search(r"<w:rFonts\b([^>]*)/?>", xml or "")
        if not g: return None
        a = re.search(r'w:ascii="([^"]+)"', g.group(1)); t = re.search(r'w:asciiTheme="(minor|major)', g.group(1))
        return a.group(1) if a else (th.get(t.group(1)) if t else None)
    blocks = {m.group(1): m.group(2) for m in re.finditer(r'<w:style\b[^>]*w:styleId="([^"]+)"[^>]*>(.*?)</w:style>', styles, re.S)}
    def style_font(sid, seen=()):
        x = blocks.get(sid)
        if x is None or sid in seen: return None
        f = font_of((re.search(r"<w:rPr>(.*?)</w:rPr>", x, re.S) or [None, None])[1])
        if f: return f
        b = re.search(r'<w:basedOn w:val="([^"]+)"', x)
        return style_font(b.group(1), seen + (sid,)) if b else None
    dd = re.search(r"<w:rPrDefault>(.*?)</w:rPrDefault>", styles, re.S)
    default = font_of(dd.group(1) if dd else "") or th.get("minor")
    names = set()
    for para in re.findall(r"<w:p[ >].*?</w:p>", body, re.S):
        ps = re.search(r'<w:pStyle w:val="([^"]+)"', para)
        pf = style_font(ps.group(1)) if ps else style_font("Normal")
        for run in re.findall(r"<w:r[ >].*?</w:r>", para, re.S):
            if not re.search(r"<w:t[ >]", run): continue
            rs = re.search(r'<w:rStyle w:val="([^"]+)"', run)
            names.add(font_of(run) or (style_font(rs.group(1)) if rs else None) or pf or default)
    return {n for n in names if n}


def base_name(font):
    """'ABCDEF+Carlito-Bold' -> 'carlito'"""
    font = font.split("+", 1)[-1]
    font = re.split(r"[-,]", font)[0]
    return re.sub(r"(MT|PS|PSMT)$", "", font).replace(" ", "").lower()


GENERIC = {"serif": "serif", "mono": "monospace"}


def fallbacks(family):
    """CSS fallbacks after the PDF's own font: the font itself if the reader has it, its metric twin, a generic."""
    key = re.sub(r"(?<=[a-z])(?=[A-Z])", " ", family).lower().replace("ps mt", "").replace(" mt", "").strip()
    twin = METRIC_TWINS.get(key) or next((t for k, t in METRIC_TWINS.items() if k.replace(" ", "") == key.replace(" ", "")), None)
    generic = "monospace" if "mono" in key or "courier" in key else "serif" if any(k in key for k in ("times", "serif", "garamond", "georgia", "cambria", "book", "roman")) else "sans-serif"
    out = [f"'{family}'"] + ([f"'{re.sub(r'(?<=[a-z])(?=[A-Z])', ' ', family)}'"] if " " not in family and re.search(r"[a-z][A-Z]", family) else [])
    base14 = {"nimbus roman": ["Times New Roman", "Times", "Liberation Serif", "Tinos"], "nimbus sans": ["Arial", "Helvetica", "Liberation Sans", "Arimo"],
              "nimbus mono": ["Courier New", "Courier", "Liberation Mono", "Cousine"]}
    for b14, names in base14.items():                 # PDF standard fonts that are not embedded: use what any PDF viewer would
        if key.startswith(b14.replace(" ", "")) or key.startswith(b14): return out + [f"'{x}'" for x in names] + [generic]
    orig = next((k for k, t in METRIC_TWINS.items() if t.replace(" ", "").lower() == key.replace(" ", "")), None)   # Carlito stands in for Calibri, so try Calibri too
    return out + ([f"'{twin}'"] if twin else []) + ([f"'{orig.title()}'"] if orig else []) + [generic]


def letter_map(pairs):
    """{(letter, glyph): count} -> {letter: glyph}. A glyph reported for several letters is a ligature (one
    shape for "fi", "ff" ...), so it is left out; each letter then takes the glyph that drew it most often.
    A letter that only ever appeared inside a ligature is left to the fallback fonts."""
    letters_of = {}
    for (u, g) in pairs: letters_of.setdefault(g, set()).add(u)
    best = {}
    for (u, g), n in pairs.items():
        if len(letters_of[g]) == 1 and n > best.get(u, (None, 0))[1]: best[u] = (g, n)
    return {u: g for u, (g, n) in best.items()}


def web_font(buf, umap):
    """Turn a PDF's embedded TrueType/OpenType subset into a font a browser will load: give it a Unicode
    letter map built from the PDF's own record of which glyph drew which letter, and an OS/2 table."""
    f = TTFont(io.BytesIO(buf))
    order = f.getGlyphOrder()
    m = {u: order[g] for u, g in umap.items() if 0 < g < len(order)}
    if not m:
        return None
    st = CmapSubtable.newSubtable(4); st.platformID, st.platEncID, st.language, st.cmap = 3, 1, 0, {u: n for u, n in m.items() if u <= 0xFFFF}
    big = {u: n for u, n in m.items() if u > 0xFFFF}
    cm = newTable("cmap"); cm.tableVersion = 0; cm.tables = [st]
    if big:
        st12 = CmapSubtable.newSubtable(12); st12.platformID, st12.platEncID, st12.language, st12.cmap = 3, 10, 0, dict(m); cm.tables.append(st12)
    f["cmap"] = cm
    if len(buf) > 60000:                   # a whole font was embedded: keep only the letters this essay uses
        from fontTools import subset
        opts = subset.Options(); opts.notdef_outline = True; opts.name_IDs = ["*"]; opts.layout_features = ["*"]; opts.drop_tables += ["DSIG"]
        sub = subset.Subsetter(opts); sub.populate(unicodes=m.keys()); sub.subset(f)
    if "OS/2" not in f:
        hh, head = f["hhea"], f["head"]
        os2 = newTable("OS/2"); os2.version = 4
        widths = [w for w, _ in f["hmtx"].metrics.values() if w]
        os2.xAvgCharWidth = int(sum(widths) / len(widths)) if widths else 500
        os2.usWeightClass, os2.usWidthClass, os2.fsType = 400, 5, 0
        upm = head.unitsPerEm
        os2.ySubscriptXSize = os2.ySuperscriptXSize = os2.ySubscriptYSize = os2.ySuperscriptYSize = upm // 2
        os2.ySubscriptXOffset = os2.ySuperscriptXOffset = 0; os2.ySubscriptYOffset = upm // 10; os2.ySuperscriptYOffset = upm // 3
        os2.yStrikeoutSize, os2.yStrikeoutPosition, os2.sFamilyClass = upm // 20, upm // 4, 0
        pan = Panose(); [setattr(pan, k, 0) for k in ("bFamilyType", "bSerifStyle", "bWeight", "bProportion", "bContrast", "bStrokeVariation", "bArmStyle", "bLetterForm", "bMidline", "bXHeight")]
        os2.panose = pan
        os2.ulUnicodeRange1 = os2.ulUnicodeRange2 = os2.ulUnicodeRange3 = os2.ulUnicodeRange4 = 0
        os2.achVendID, os2.fsSelection = "NONE", 0x40
        os2.usFirstCharIndex, os2.usLastCharIndex = min(min(m), 0xFFFF), min(max(m), 0xFFFF)
        os2.sTypoAscender, os2.sTypoDescender, os2.sTypoLineGap = hh.ascent, hh.descent, hh.lineGap
        os2.usWinAscent, os2.usWinDescent = max(0, hh.ascent), max(0, -hh.descent)
        os2.ulCodePageRange1, os2.ulCodePageRange2 = 1, 0
        os2.sxHeight, os2.sCapHeight, os2.usDefaultChar, os2.usBreakChar, os2.usMaxContext = upm // 2, upm * 7 // 10, 0, 32, 1
        f["OS/2"] = os2
    if "post" in f:
        f["post"].formatType = 3.0          # glyph names are not needed and some subsets store them badly
    import time
    f["head"].created = f["head"].modified = int(time.time()) + 2082844800   # seconds since 1904
    out = io.BytesIO(); f.save(out)
    return out.getvalue()


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    src, out = sys.argv[1], sys.argv[2]
    ext = os.path.splitext(src)[1].lower()
    if ext != ".pdf" and ext not in WORD_TYPES | TEXT_TYPES:
        sys.exit(f"{ext} is not a format this script reads (PDF, Word-type files, .txt or .md).")
    tmp = tempfile.mkdtemp()
    try:
        pdf = src if ext == ".pdf" else text_to_pdf(src, tmp) if ext in TEXT_TYPES else to_pdf(src, tmp)
        doc = pymupdf.open(pdf)
        key = lambda name: re.sub(r"[^a-z0-9]", "", name.split("+", 1)[-1].lower())
        # pass 1: every font, and which glyph drew which letter in it (from the text trace)
        fonts_of, info, trace = {}, {}, {}
        for page in doc:
            fonts_of[page.number] = set()
            for f in page.get_fonts():
                k = key(f[3] or f[4]); fonts_of[page.number].add(k)
                if k not in info: info[k] = {"name": (f[3] or f[4]).split("+", 1)[-1], "xref": f[0], "type": f[2]}
            for sp in page.get_texttrace():
                t = trace.setdefault(key(sp["font"]), {})
                for ch in sp["chars"]:
                    if ch[0] > 31 and ch[1] > 0: t[(ch[0], ch[1])] = t.get((ch[0], ch[1]), 0) + 1
        # pass 2: can a browser show each font? Repaired embedded TrueType/OpenType: yes. Not embedded at all: yes,
        # through the fallbacks, as any PDF viewer would. Type 3, embedded Type 1 or bare CFF: no.
        fonts, faces = [], {}
        for k, f in info.items():
            _, fext, typ, buf = doc.extract_font(f["xref"])
            pairs = {}
            for tk, t in trace.items():                   # the trace may spell the name differently ("DejaVuSerif" / "DejaVu Serif Book")
                if tk and (k.startswith(tk) or tk.startswith(k)): pairs.update(t)
            f["ok"] = False
            if f["type"] == "Type3":
                pass
            elif not buf:
                f["ok"] = True
            elif fext in ("ttf", "otf"):
                try:
                    ttf = web_font(buf, letter_map(pairs))
                    if ttf: f["ok"], f["ttf"] = True, ttf
                except Exception as e:
                    print(f"note: could not repair {f['name']} ({e})", file=sys.stderr)
        used = sorted(f["name"] for f in info.values())
        pages, notes, shapes = [], [], []
        for page in doc:
            n = page.number + 1
            exact_text = all(info[k]["ok"] for k in fonts_of[page.number])
            svg = page.get_svg_image(text_as_path=not exact_text)
            if not exact_text: shapes.append(n)
            svg = re.sub(r">\s+<", "><", svg.split("?>", 1)[-1].strip())
            svg = re.sub(r'\bid="([^"]+)"', rf'id="p{n}-\1"', svg)                 # ids must be unique once every page is in one document
            svg = re.sub(r'(url\(#|href="#)([^)"]+)', rf"\g<1>p{n}-\2", svg)
            for fam, attrs in re.findall(r'font-family="([^"]+)"([^>]*)', svg):
                k = max((k for k in info if info[k].get("ttf") and k.startswith(key(fam))), key=len, default=None)
                if k:
                    bold = 'font-weight="bold"' in attrs; italic = 'font-style="italic"' in attrs
                    faces[(fam, bold, italic)] = info[k]["ttf"]
            svg = re.sub(r'font-family="([^"]+)"', lambda g: 'font-family="' + ", ".join(["'pdf " + g.group(1) + "'"] + fallbacks(g.group(1))).replace('"', "&quot;") + '"', svg)
            words = [[round(w[0], 1), round(w[1], 1), round(w[2], 1), round(w[3], 1), w[4]] for w in page.get_text("words")]
            if not words:
                notes.append(f"Page {n} has no text layer (probably a scan), so it cannot be highlighted.")
            pages.append({"w": round(page.rect.width, 1), "h": round(page.rect.height, 1), "svg": svg, "words": words})
        fonts = [{"family": "pdf " + fam, "weight": "bold" if b else "normal", "style": "italic" if i else "normal",
                  "ttf": base64.b64encode(ttf).decode()} for (fam, b, i), ttf in faces.items()]
        if shapes:
            notes.append((f"Pages {', '.join(map(str, shapes))} use" if len(shapes) > 1 else f"Page {shapes[0]} uses")
                         + " a font browsers cannot load, so it is drawn as shapes: exact to look at, but the text cannot be selected.")
        if ext == ".docx":
            have = {base_name(u) for u in used}
            for name in sorted(docx_fonts(src)):
                if name.replace(" ", "").lower() not in have:
                    twin = METRIC_TWINS.get(name.lower())
                    notes.append(f"{name} is not installed on the computer that made this copy; it is shown in "
                                 + (f"{twin}, which has the same letter widths, so line and page breaks match."
                                    if twin else "a substitute font, so line and page breaks may differ from Word."))
        if ext in TEXT_TYPES:
            notes.append("This essay was typed or pasted, so the grader set it on A4 pages itself. Page numbers "
                         "refer to these pages, not to any copy you made.")
        for n in notes:
            print("note:", n, file=sys.stderr)
        data = {"source": os.path.basename(src), "saved": saved_time(src, ext), "fonts": fonts,
                "font_notes": notes, "pages": pages}
        with open(out, "w", encoding="utf8") as fh:
            json.dump(data, fh, ensure_ascii=False, separators=(",", ":"))
        kb = os.path.getsize(out) / 1024
        print(f"{len(pages)} pages, {kb:.0f} KB -> {out}", file=sys.stderr)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    main()
