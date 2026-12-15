# -*- coding: utf-8 -*-
"""Извлечение старой ПЗ (PDF) в блоки: абзацы, заголовки (по жирности), таблицы
(pdfplumber + собственная склейка строк в ячейках), рисунки (кропы страниц), формулы
с номерами. Индексы и показатели степени распознаются по эффективному кеглю
(size x масштаб текстовой матрицы) и помечаются _{..} / ^{..}.
Результат: pdf_blocks.json, figs/*.png, pdf_blocks_report.txt."""
import json
import os
import re
import statistics
import subprocess
import sys

import pdfplumber
from PIL import Image

sys.stdout.reconfigure(encoding="utf-8")

HERE = os.path.dirname(os.path.abspath(__file__))
PDF = (r"C:\диплом\github\diploma_db\07_Архив_предыдущих_версий\изменения от 16.12.2026"
       r"\ВКР_ИМРУВ_Ка-226Т_пояснительная_записка.pdf")
FIGS = os.path.join(HERE, "figs")
PAGES = os.path.join(HERE, "pages")
DPI = 200
BASE_L = 85.2
BASE_R = 552.6

UNITS = [
    ("referat", 2, 3), ("vvedenie", 9, 10), ("ch1", 11, 12), ("ch2", 13, 14), ("ch3", 15, 18),
    ("ch4", 19, 25), ("ch5", 26, 30), ("ch6", 31, 34), ("ch8", 46, 50), ("zakl", 84, 86),
    ("sources", 87, 90), ("appAD", 91, 123), ("appZHIK", 138, 147),
]

RE_CAP = re.compile(r"^(Таблица|Рисунок)\s+(\S+?)\s*[—–-]\s*(.*)$")
RE_HEAD = re.compile(r"^((?:\d+|[А-ЯЁ])(?:\.(?:\d+|[А-ЯЁ]+))*\.?)\s+(\S.*)$")
RE_UPPER = re.compile(r"^[А-ЯЁ0-9IVX\s«»–—.,:()\d№/]{6,}$")
RE_FORM = re.compile(r"^(.*?)[,\s]?\s{1,}\((\d+(?:\.\d+)*[а-я]?)\)$")


def eff_size(w):
    best = 0.0
    for c in w["chars"]:
        sz = c.get("size") or 0.0
        m = c.get("matrix") or (1, 0, 0, 1, 0, 0)
        best = max(best, sz * max(abs(m[0]), abs(m[3]), 1e-6))
    return best


def bold_share(w):
    ch = [c for c in w["chars"] if c["text"].strip()]
    if not ch:
        return 0.0
    return sum(1 for c in ch if "Bold" in c.get("fontname", "")) / float(len(ch))


def words_of(page):
    out = []
    try:
        raw = page.extract_words(x_tolerance=2, y_tolerance=3.5, keep_blank_chars=False,
                                 extra_attrs=["size"], return_chars=True)
    except TypeError:
        raw = page.extract_words(x_tolerance=2, y_tolerance=3.5, keep_blank_chars=False,
                                 extra_attrs=["size"])
        for w in raw:
            w["chars"] = [c for c in page.chars if w["x0"] - 0.6 <= c["x0"] and c["x1"] <= w["x1"] + 0.6
                          and w["top"] - 0.6 <= c["top"] <= w["bottom"] + 0.6]
    for w in raw:
        if not w["text"].strip():
            continue
        w["eff"] = eff_size(w)
        w["bold"] = bold_share(w) >= 0.6
        out.append(w)
    return out


def assemble(words):
    """Слова одной строки -> (текст, x0, x1). Мелкие слова — индексы/показатели степени."""
    toks = []
    for w in words:
        if w.get("_small") and toks:
            toks[-1]["t"] += ("_{" if w["_sub"] else "^{") + w["text"] + "}"
            toks[-1]["x1"] = w["x1"]
            continue
        if toks:
            gap = w["x0"] - toks[-1]["x1"]
            if gap < 0.8:
                toks[-1]["t"] += w["text"]
                toks[-1]["x1"] = w["x1"]
                continue
            if gap >= 25.0:
                toks[-1]["t"] += "   " + w["text"]
                toks[-1]["x1"] = w["x1"]
                continue
        toks.append(dict(t=w["text"], x0=w["x0"], x1=w["x1"]))
    if not toks:
        return None
    return (" ".join(tk["t"] for tk in toks).strip(), toks[0]["x0"], toks[-1]["x1"])


def build_lines(words, modal):
    """Строки из слов. У полноразмерных знаков верх бокса одинаков, поэтому индекс/показатель
    степени узнаётся по смещению верха относительно медианы строки (и по кеглю)."""
    big = sorted([w for w in words if w["eff"] >= modal * 0.72], key=lambda w: (w["top"], w["x0"]))
    small = [w for w in words if w["eff"] < modal * 0.72]
    lines = []
    for w in big:
        if lines and abs(w["top"] - lines[-1]["ref"]) <= 6.0:
            w["line_top"] = lines[-1]["ref"]
            lines[-1]["words"].append(w)
        else:
            lines.append(dict(ref=w["top"], words=[w]))
            w["line_top"] = w["top"]
    for l in lines:
        l["top"] = l["ref"]
        l["size"] = statistics.median(x["eff"] for x in l["words"])
        l["bottom"] = l["top"] + l["size"]
    for w in big:
        if abs(w["top"] - w["line_top"]) >= 0.6:      # подняты без уменьшения кегля
            w["_small"] = True
            w["_sub"] = w["top"] > w["line_top"]
    for w in small:
        c = (w["top"] + w["bottom"]) / 2.0
        best = min(lines, key=lambda l: abs(c - (l["top"] + l["size"] / 2.0)))
        if abs(c - (best["top"] + best["size"] / 2.0)) >= 11.0:
            continue
        w["_small"] = True
        w["_sub"] = w["top"] >= best["top"]
        best["words"].append(w)
    out = []
    for l in lines:
        ws = sorted(l["words"], key=lambda w: w["x0"])
        a = assemble(ws)
        if a is None:
            continue
        text, x0, x1 = a
        out.append(dict(text=text, x0=x0, x1=x1, top=l["top"], bottom=l["bottom"],
                        bold=any(w["bold"] for w in ws), size=max(w["eff"] for w in ws)))
    return out


def lines_of(page, words=None):
    words = words_of(page) if words is None else words
    if not words:
        return []
    cnt = {}
    for w in words:
        k = round(w["eff"])
        cnt[k] = cnt.get(k, 0) + 1
    modal = max(cnt.items(), key=lambda kv: kv[1])[0]
    out = []
    for l in build_lines(words, modal):
        t = l["text"]
        if re.fullmatch(r"\d{1,3}", t) and (l["top"] > 765 or l["top"] < 50):
            continue
        out.append(l)
    return out


def render_page(pno):
    os.makedirs(PAGES, exist_ok=True)
    out = os.path.join(PAGES, "p%03d" % pno)
    png = out + "-%03d.png" % pno
    if not os.path.exists(png):
        subprocess.run(["pdftoppm", "-png", "-r", str(DPI), "-f", str(pno), "-l", str(pno),
                        PDF, out], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return png


def crop_figure(pno, box, idx):
    png = render_page(pno)
    k = DPI / 72.0
    x0, top, x1, bottom = box
    m = 3.0
    with Image.open(png) as im:
        w, h = im.size
        bx = (max(0, int((x0 - m) * k)), max(0, int((top - m) * k)),
              min(w, int((x1 + m) * k)), min(h, int((bottom + m) * k)))
        os.makedirs(FIGS, exist_ok=True)
        path = os.path.join(FIGS, "fig_%03d_%02d.png" % (pno, idx))
        im.crop(bx).save(path)
        return path, (x1 - x0) / 72.0 * 2.54, (bottom - top) / 72.0 * 2.54


def table_rows(tb, words):
    """Текст ячеек по геометрии: строки внутри ячейки склеиваются без пробела,
    если слово разорвано (строка доведена до края ячейки, продолжение короткое)."""
    grid = [[c for c in r.cells] for r in tb.rows]
    cache = {}

    def cell_text(bbox):
        if bbox is None:
            return None
        if bbox in cache:
            return cache[bbox]
        x0, top, x1, bottom = bbox
        inside = [w for w in words if x0 - 1 <= w["x0"] and w["x1"] <= x1 + 1
                  and top - 1 <= w["top"] and w["bottom"] <= bottom + 1]
        if not inside:
            cache[bbox] = ""
            return ""
        cnt = {}
        for w in inside:
            k = round(w["eff"])
            cnt[k] = cnt.get(k, 0) + 1
        modal = max(cnt.items(), key=lambda kv: kv[1])[0]
        ls = build_lines(inside, modal)
        parts = []
        for l in ls:
            if parts:
                prev = parts[-1]
                nxt = l["text"].split(" ")[0]
                if (len(nxt) <= 5 and nxt[:1].islower() and prev["text"][-1:].isalpha()
                        and ((prev["x1"] >= x1 - 2.5 and l["x0"] < x0 + 2.5)
                             or (x1 - x0 < 75 and len(ls) == 2 and len(prev["text"]) <= 12))):
                    parts[-1] = dict(text=prev["text"] + l["text"], x1=l["x1"])
                    continue
                parts[-1] = dict(text=prev["text"] + " " + l["text"], x1=l["x1"])
            else:
                parts.append(dict(text=l["text"], x1=l["x1"]))
        res = re.sub(r"\s+", " ", parts[0]["text"]).strip() if parts else ""
        cache[bbox] = res
        return res

    return [[cell_text(c) for c in row] for row in grid]


def extract_unit(pdf, p0, p1, warns):
    blocks = []
    pb = None
    prev_hyph = False
    for pno in range(p0, p1 + 1):
        page = pdf.pages[pno - 1]
        words = words_of(page)
        lines = lines_of(page, words)
        tables = []
        for tb in page.find_tables():
            data = table_rows(tb, words)
            if not data:
                continue
            tables.append(dict(top=tb.bbox[1], bottom=tb.bbox[3], x0=tb.bbox[0], x1=tb.bbox[2],
                               rows=data))
        images = []
        for i, im in enumerate(page.images):
            box = (im["x0"], im["top"], im["x1"], im["bottom"])
            if box[2] - box[0] < 40 or box[3] - box[1] < 40:
                continue
            images.append(dict(top=box[1], bottom=box[3], box=box, idx=i))
        items = []
        for t in tables:
            items.append(("table", t["top"], t))
        for im in images:
            items.append(("img", im["top"], im))
        for l in lines:
            cy = (l["top"] + l["bottom"]) / 2.0
            if any(t["x0"] - 2 <= l["x0"] and t["top"] - 1 <= cy <= t["bottom"] + 1 for t in tables):
                continue
            items.append(("line", l["top"], l))
        items.sort(key=lambda it: it[1])
        first_text = True
        for kind, _top, obj in items:
            if kind == "table":
                rows = [r for r in obj["rows"] if any(c for c in r)]
                if blocks and blocks[-1]["t"] == "table":
                    if rows and rows[0] == blocks[-1]["rows"][0]:
                        rows = rows[1:]
                    blocks[-1]["rows"].extend(rows)
                else:
                    blocks.append(dict(t="table", rows=rows, page=pno))
                pb = obj["bottom"]
                prev_hyph = False
                first_text = False
                continue
            if kind == "img":
                path, w, h = crop_figure(pno, obj["box"], obj["idx"])
                blocks.append(dict(t="img", path=path, w=round(w, 2), h=round(h, 2), page=pno))
                pb = obj["bottom"]
                prev_hyph = False
                first_text = False
                continue
            l = obj
            t = l["text"]
            if pb is not None:
                gap = l["top"] - pb
            else:
                gap = 99.0 if (first_text and (not blocks or blocks[-1]["t"] != "p")) else 0.0
            first_text = False
            m = RE_CAP.match(t)
            if m:
                num = m.group(2)
                txt = "%s %s \u2014 %s" % (m.group(1), num, m.group(3).strip())
                tk = "tcap" if m.group(1) == "Таблица" else "fcap"
                if l["x1"] > BASE_R - 6 and len(txt) > 95:
                    tk = "capwrap"
                blocks.append(dict(t=tk, kind=m.group(1), text=txt, page=pno))
                pb = l["bottom"]
                prev_hyph = False
                continue
            if blocks and blocks[-1]["t"] == "capwrap" and gap < 16 and not l["bold"]:
                blocks[-1]["text"] += " " + t
                blocks[-1]["t"] = "tcap" if blocks[-1]["kind"] == "Таблица" else "fcap"
                pb = l["bottom"]
                prev_hyph = False
                continue
            hm = RE_HEAD.match(t)
            if hm and l["bold"] and len(t) < 95 and l["x1"] < 540 and l["x0"] < BASE_L + 40:
                num = hm.group(1).rstrip(".")
                blocks.append(dict(t="h", lvl=min(len(num.split(".")), 3), num=num,
                                   text=hm.group(2).strip(), page=pno))
                pb = l["bottom"]
                prev_hyph = False
                continue
            if l["bold"] and RE_UPPER.match(t) and len(t) < 70 and sum(ch.isalpha() for ch in t) >= 3:
                blocks.append(dict(t="h", lvl=1, num="", text=t.strip(), page=pno))
                pb = l["bottom"]
                prev_hyph = False
                continue
            lgap, rgap = l["x0"] - BASE_L, BASE_R - l["x1"]
            centered = abs(lgap - rgap) < 10 and lgap > 25 and len(t) < 130 and gap >= 8
            fm = RE_FORM.match(t)
            if fm and (l["x1"] > BASE_R - 40 or re.search(r"[=√·²_^]", t)) and len(t) < 170 \
                    and len(t.split()) <= 16 \
                    and (l["x0"] > BASE_L + 12 or centered) and not l["bold"]:
                blocks.append(dict(t="formula", text=fm.group(1).strip(" ,"), num=fm.group(2), page=pno))
                pb = l["bottom"]
                prev_hyph = False
                continue
            if centered:
                blocks.append(dict(t="center", text=t, page=pno, math=bool(re.search(r"[=√]", t))))
                pb = l["bottom"]
                prev_hyph = False
                continue
            cont = (blocks and blocks[-1]["t"] == "p" and gap < 28 and l["x0"] <= BASE_L + 12)
            if cont:
                if prev_hyph:
                    blocks[-1]["text"] = blocks[-1]["text"][:-1] + t
                else:
                    blocks[-1]["text"] += " " + t
            else:
                blocks.append(dict(t="p", text=t, page=pno))
            pb = l["bottom"]
            prev_hyph = t.endswith("-")
    return blocks


def postprocess(name, blocks):
    """Многострочные формулы, склейка подписей рисунков, нумерация заголовков приложения Д."""
    out = []
    i = 0
    while i < len(blocks):
        b = blocks[i]
        nxt = blocks[i + 1] if i + 1 < len(blocks) else None
        if b["t"] == "center" and b.get("math") and nxt and nxt["t"] == "formula" \
                and not b["text"].rstrip().endswith(":"):
            out.append(dict(t="formula", text=b["text"].rstrip(" ,;") + " " + nxt["text"],
                            num=nxt["num"], page=b["page"]))
            i += 2
            continue
        if b["t"] == "tcap" and nxt and nxt["t"] == "p" and len(nxt["text"]) < 60                 and nxt["text"][:1].islower() and i + 2 < len(blocks) and blocks[i + 2]["t"] == "table":
            out.append(dict(t="tcap", text=b["text"] + " " + nxt["text"], page=b["page"]))
            i += 2
            continue
        if b["t"] == "fcap" and nxt and nxt["t"] in ("p", "center") and nxt["page"] == b["page"] \
                and nxt["text"][:1].islower() and len(nxt["text"]) < 120:
            out.append(dict(t="fcap", text=b["text"] + " " + nxt["text"], page=b["page"]))
            i += 2
            continue
        if b["t"] == "p" and re.fullmatch(r"[A-Za-zА-Яа-яЁёΣ ]{1,12}", b["text"]) and len(b["text"]) <= 10:
            i += 1
            continue
        if b["t"] == "h" and name == "appAD" and b["num"] and b["num"][0].isdigit():
            b = dict(b, num="Д." + b["num"])
        out.append(b)
        i += 1
    return out


def main():
    warns = []
    result = {}
    with pdfplumber.open(PDF) as pdf:
        for name, p0, p1 in UNITS:
            result[name] = postprocess(name, extract_unit(pdf, p0, p1, warns))
    json.dump(result, open(os.path.join(HERE, "pdf_blocks.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    rep = []
    for name, bl in result.items():
        rep.append("=" * 12 + " %s (%d blocks)" % (name, len(bl)))
        for i, b in enumerate(bl):
            prev = bl[i - 1] if i else None
            nxt = bl[i + 1] if i + 1 < len(bl) else None
            if b["t"] == "table":
                rep.append("%4d TABLE %dx%d: %s" % (i, len(b["rows"]), len(b["rows"][0]) if b["rows"] else 0,
                                                     " | ".join(b["rows"][0]) if b["rows"] else ""))
                if not prev or prev["t"] not in ("tcap", "table"):
                    warns.append("%s: таблица без подписи (стр.%d)" % (name, b["page"]))
            elif b["t"] == "img":
                rep.append("%4d IMG %.1fx%.1f cm p%d" % (i, b["w"], b["h"], b["page"]))
                if not nxt or nxt["t"] != "fcap":
                    warns.append("%s: рисунок без подписи (стр.%d)" % (name, b["page"]))
            elif b["t"] in ("tcap", "fcap"):
                rep.append("%4d %s %s" % (i, b["t"].upper(), b["text"]))
                if b["t"] == "tcap" and (not nxt or nxt["t"] != "table"):
                    warns.append("%s: подпись таблицы без таблицы: %s" % (name, b["text"][:50]))
            else:
                extra = ("[%s L%d] " % (b["num"], b["lvl"])) if b["t"] == "h" else \
                        ("[%s] " % b["num"] if b["t"] == "formula" else "")
                rep.append("%4d %-7s %s%s" % (i, b["t"], extra, b["text"]))
    rep.append("=" * 12 + " WARNINGS")
    rep.extend(sorted(set(warns)))
    open(os.path.join(HERE, "pdf_blocks_report.txt"), "w", encoding="utf-8").write("\n".join(rep))


if __name__ == "__main__":
    main()
