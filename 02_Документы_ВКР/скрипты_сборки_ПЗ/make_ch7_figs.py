# -*- coding: utf-8 -*-
"""Рисунки 7.1–7.3 главы 7 из материалов предзащиты (слайды, чертежи КОМПАС от 15.12.2026).
Вызываются из той же папки, что и build_pz2.py: результат — figs/ch7_1.png … ch7_3.png.
После перестроения чертежей под редакцию модели 16.12.2026 заменить источники."""
import os

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
SLIDES = (r"C:\диплом\github\diploma_db\02_Документы_ВКР\предзащита\slides_img")
OUT = os.path.join(HERE, "figs")
os.makedirs(OUT, exist_ok=True)

# 7.1 — кинематическая схема (лист ИМРУВ.463131.001.02, без основной надписи)
Image.open(os.path.join(SLIDES, "kin_full.png")).crop((140, 60, 1300, 960)).save(os.path.join(OUT, "ch7_1.png"))
# 7.2 — разрез А–А сборки
Image.open(os.path.join(SLIDES, "section.png")).crop((0, 120, 917, 1015)).save(os.path.join(OUT, "ch7_3.png"))
# 7.3 — изометрия 3D-модели
Image.open(os.path.join(SLIDES, "iso.png")).crop((60, 40, 1063, 977)).save(os.path.join(OUT, "ch7_2.png"))
print("ok")
