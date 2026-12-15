# -*- coding: utf-8 -*-
"""Проверка собранной модели ПЗ: устаревшие числа, ссылки на таблицы/рисунки/формулы,
последовательность номеров. Результат — verify2_report.txt."""
import re
import sys

sys.path.insert(0, ".")
import build_pz2 as b

U = b.build_model()
out = []
STALE = ["61804", "2,8 кг", "137,5", "117,8", "3.4", "128,9", "113,9", "79,1", "Иванов", "Петров", "XXX",
         "(11.1)", "(11.2)", "17.1", "18.1", "19.1", "таблица 9.1", "раздел 14", "раздел 20", "раздел 11)",
         "5.6", "ОСТ 1 0039686", "ИМРУВ_NX_датчики", "AS504 8A", "2,87", "3,38", "   "]


def texts():
    for key, bl in U.items():
        for x in bl:
            k = x["k"]
            if k in ("p", "pleft", "center", "tcap", "fcap"):
                t = "".join(r[0] for r in x["runs"]) if x.get("runs") else x.get("text", "")
                yield key, k, t
            elif k == "h":
                yield key, k, x["text"]
            elif k == "table" and "rows" in x:
                for r in x["rows"]:
                    for c in r:
                        yield key, "cell", c
            elif k == "table":
                yield key, "cell", "\n".join(t.text or "" for t in x["el"].iter(b.W + "t"))


def refs(s):
    for m in re.finditer(r"(таблиц[а-яё]*|рисун[а-яё]*|формул[а-яё]*|модел[а-яё]*|уравнени[а-яё]*)\s*\(?\s*([А-ЯД]?\d*(?:\.\d+)+)", s, re.I):
        yield m.group(1).lower(), m.group(2)
    for m in re.finditer(r"\((\d+\.\d+|[ДЕ]\.\d+)\)", s):
        yield "()", m.group(1)


defined = dict(tcap=set(), fig=set(), formula=set(), head=set())
for key, bl in U.items():
    for x in bl:
        k = x["k"]
        if k == "tcap":
            defined["tcap"].add(re.match(r"Таблица\s+(\S+)", x["text"]).group(1))
        elif k == "img" and x.get("cap") or k == "fcap":
            cap = x.get("cap") or x["text"]
            defined["fig"].add(re.match(r"Рисунок\s+(\S+)", cap).group(1))
        elif k == "formula":
            for n in x["num"].replace(")", "").split(","):
                defined["formula"].add(n.strip().lstrip("("))
        elif k == "h":
            m = re.match(r"^(\d+(?:\.\d+)*|[ДЕ]\.\d+(?:\.\d+)*)\s", x["text"])
            if m:
                defined["head"].add(m.group(1))
        elif k == "table" and "rows" in x:
            pass
out.append("ОПРЕДЕЛЕНО: таблиц %d, рисунков %d, формул %d, заголовков %d" % tuple(len(v) for v in defined.values()))

for key, k, s in texts():
    for w in STALE:
        if w in s:
            i = s.find(w)
            out.append("STALE %s/%s «%s»: …%s…" % (key, k, w, s[max(0, i - 40):i + 40]))
    for kind, num in refs(s):
        num = num.rstrip(".,);")
        if kind.startswith("таблиц") and num not in defined["tcap"] and not re.search(r"приложения|СН\b", s[max(0, s.find(num) - 10):s.find(num) + len(num) + 12]):
            out.append("REF? %s/%s таблица %s: …%s…" % (key, k, num, s[max(0, s.find(num) - 40):s.find(num) + 30]))
        elif kind.startswith("рисун") and num not in defined["fig"]:
            out.append("REF? %s/%s рисунок %s: …%s…" % (key, k, num, s[max(0, s.find(num) - 40):s.find(num) + 30]))
        elif kind in ("", "()", "формулы", "формуле", "формул", "модели", "модел", "уравнение", "уравнения", "уравнении") \
                and num not in defined["formula"] and not re.match(r"^(29|25|27|14)\.", num) and not re.match(r"^\d+\.\d+$", num.split(".")[0] and num) is None:
            if num in defined["tcap"] or num in defined["fig"] or num in defined["head"]:
                continue
            out.append("REF? %s/%s формула (%s): …%s…" % (key, k, num, s[max(0, s.find(num) - 40):s.find(num) + 30]))
# последовательность номеров в главах
for name, st in (("таблиц", defined["tcap"]), ("рисунков", defined["fig"]), ("формул", defined["formula"])):
    seq = {}
    for n in st:
        a, _, c = n.rpartition(".")
        seq.setdefault(a, []).append(int(c) if c.isdigit() else 0)
    for a, lst in sorted(seq.items()):
        lst = sorted(lst)
        if lst != list(range(1, len(lst) + 1)) and not a.startswith("Д"):
            out.append("НОМЕРА %s %s*: %s" % (name, a, lst))
open("verify2_report.txt", "w", encoding="utf-8").write("\n".join(out))
print(len(out))
