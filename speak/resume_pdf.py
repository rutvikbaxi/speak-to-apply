"""Draws a resume PDF in the ESSEC CV format.

Layout (matches ESSEC_CV_Template.pdf): name in capitals and contact line centred; then EDUCATION,
PROJECTS, WORK EXPERIENCE, CERTIFICATIONS, SKILLS, each a bold heading with a rule under it.
Entry titles are bold on the left with bold dates on the right; bullets are indented. Times, black.
"""
import os
import pymupdf

PAGE = pymupdf.paper_rect("a4")
L, R, TOP, BOTTOM = 36, PAGE.width - 36, 34, PAGE.height - 34
ENTRY_X = L + 12                    # entry titles are indented under the section heading
BULLET_X, TEXT_X = L + 30, L + 40   # bullet dot and hanging indent
SIZE, LEAD = 10, 12.4               # body font size and line spacing

# Times New Roman where available (macOS, or Liberation Serif on Linux), else the PDF's built-in Times
_CANDIDATES = [
    ("/System/Library/Fonts/Supplemental/Times New Roman.ttf", "/System/Library/Fonts/Supplemental/Times New Roman Bold.ttf"),
    ("/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf", "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"),
    ("/Library/Fonts/Times New Roman.ttf", "/Library/Fonts/Times New Roman Bold.ttf"),
]


def _fonts():
    for reg, bold in _CANDIDATES:
        if os.path.exists(reg) and os.path.exists(bold):
            return {"reg": (pymupdf.Font(fontfile=reg), reg), "bold": (pymupdf.Font(fontfile=bold), bold)}
    return {"reg": (pymupdf.Font("tiro"), None), "bold": (pymupdf.Font("tibo"), None)}


class _Writer:
    def __init__(self):
        self.doc = pymupdf.open()
        self.f = _fonts()
        self.page = None
        self.new_page()

    def new_page(self):
        self.page = self.doc.new_page(width=PAGE.width, height=PAGE.height)
        for key, (font, path) in self.f.items():
            if path: self.page.insert_font(fontname=key, fontfile=path)
        self.y = TOP

    def ensure(self, h):
        if self.y + h > BOTTOM: self.new_page()

    def width(self, text, bold=False, size=SIZE):
        return self.f["bold" if bold else "reg"][0].text_length(text, fontsize=size)

    def put(self, x, text, bold=False, size=SIZE, y=None):
        key = "bold" if bold else "reg"
        name = key if self.f[key][1] else {"reg": "tiro", "bold": "tibo"}[key]   # built-in Times fallback
        self.page.insert_text((x, self.y if y is None else y), text, fontname=name, fontsize=size, color=(0, 0, 0))

    def wrap(self, text, max_w, bold=False, size=SIZE):
        lines, cur = [], ""
        for word in str(text or "").split():
            t = f"{cur} {word}".strip()
            if self.width(t, bold, size) <= max_w or not cur: cur = t
            else: lines.append(cur); cur = word
        if cur: lines.append(cur)
        return lines or [""]

    # ---- building blocks ----
    def centred(self, text, size, gap):
        self.y += size
        self.put((PAGE.width - self.width(text, size=size)) / 2, text, size=size)
        self.y += gap

    def heading(self, text):
        self.ensure(LEAD * 4 + 18)     # keep a heading with its first entry
        self.y += 19
        self.put(L, text.upper(), bold=True)
        self.page.draw_line((L, self.y + 2.5), (R, self.y + 2.5), color=(0, 0, 0), width=0.8)
        self.y += 4

    def row(self, left, right="", left_bold=True, right_bold=True, x=ENTRY_X):
        """Left text (wrapped) with right-aligned text on its first line."""
        rw = self.width(right, right_bold) if right else 0
        lines = self.wrap(left, R - x - (rw + 12 if right else 0), left_bold)
        self.ensure(LEAD * len(lines))
        for i, ln in enumerate(lines):
            self.y += LEAD
            self.put(x, ln, bold=left_bold)
            if i == 0 and right: self.put(R - rw, right, bold=right_bold)

    def bullets(self, items):
        for item in items or []:
            lines = self.wrap(item, R - TEXT_X)
            self.ensure(LEAD * len(lines))
            for i, ln in enumerate(lines):
                self.y += LEAD
                if i == 0: self.put(BULLET_X, "•")
                self.put(TEXT_X, ln)
        self.y += 4


# characters AI models often emit that Times fonts lack (they would print as gaps or "?")
_REPLACE = {"\u2010": "-", "\u2011": "-", "\u2012": "-", "\u00ad": "", "\u00a0": " ", "\u202f": " ", "\u2009": " ",
            "\u2192": "->", "\u2190": "<-", "\u20b9": "INR ", "\u2248": "~", "\u2264": "<=", "\u2265": ">=", "\u00d7": "x"}


def _clean(v):
    if isinstance(v, str):
        for a, b in _REPLACE.items(): v = v.replace(a, b)
        return v
    if isinstance(v, list): return [_clean(x) for x in v]
    if isinstance(v, dict): return {k: _clean(x) for k, x in v.items()}
    return v


def _dates(a, b):
    a, b = (a or "").strip(), (b or "").strip()
    return f"{a} - {b}" if a and b else (a or b)


def render(p: dict) -> bytes:
    p = _clean(p)
    w = _Writer()
    w.centred((p.get("name") or "Your Name").upper(), 16, 3)
    contact = ", ".join(x for x in (p.get("email"), p.get("phone"), p.get("linkedin")) if x)
    if contact: w.centred(contact, 9, 2)

    if p.get("education"):
        w.heading("Education")
        for e in p["education"]:
            school = ", ".join(x for x in ((e.get("school") or "").upper(), e.get("location")) if x)
            w.row(school, _dates(e.get("start"), e.get("end") or e.get("year")))
            if e.get("degree") or e.get("grade"):
                w.row(e.get("degree", ""), e.get("grade", ""), left_bold=False)
            w.y += 3

    if p.get("projects"):
        w.heading("Projects")
        for pr in p["projects"]:
            w.row(pr.get("name", ""), _dates(pr.get("start"), pr.get("end")))
            w.bullets(pr.get("bullets"))

    if p.get("experience"):
        w.heading("Work Experience")
        for e in p["experience"]:
            title = ", ".join(x for x in (e.get("title"), e.get("company"), e.get("location")) if x)
            w.row(title, _dates(e.get("start"), e.get("end")))
            w.bullets(e.get("bullets"))
            if not e.get("bullets"): w.y += 4

    certs, ach = p.get("certifications") or [], p.get("achievements") or []
    if certs or ach:
        w.heading("Certifications" if not ach else "Achievements" if not certs else "Certifications & Achievements")
        w.bullets(certs + ach)

    skills = []
    if p.get("skills"): skills.append(", ".join(p["skills"]))
    if p.get("languages"): skills.append("Languages: " + ", ".join(p["languages"]))
    if skills:
        w.heading("Skills")
        w.bullets(skills)

    return w.doc.tobytes(garbage=3, deflate=True)
