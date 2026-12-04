// Генерация файла "ПОЯСНЕНИЕ ДЛЯ ПОСТРОЕНИЯ" (деталировка)
const B = require("./gen_agregat_base.js");
const { h1, h2, h3, p_body, p_runs, bullet, caption, formula, makeTable,
  FONT, SZ_BODY, SZ_H1, SZ_H2, SZ_H3, SZ_TBL, SZ_FOOT, LINE_15,
  Document, Packer, Paragraph, TextRun, Footer, AlignmentType, HeadingLevel,
  PageNumber, PageBreak, WidthType, fs } = B;
const { ImageRun } = require("docx");

const children = [];
const DRAW = "/home/z/my-project/work/drawings";

// Титул
children.push(new Paragraph({
  alignment: AlignmentType.CENTER, spacing: { before: 1000, after: 0, line: LINE_15 },
  children: [new TextRun({ text: "МИНИСТЕРСТВО НАУКИ И ВЫСШЕГО ОБРАЗОВАНИЯ РОССИЙСКОЙ ФЕДЕРАЦИИ", font: FONT, size: 24, bold: true })],
}));
children.push(new Paragraph({
  alignment: AlignmentType.CENTER, spacing: { after: 0, line: LINE_15 },
  children: [new TextRun({ text: "МОСКОВСКИЙ АВИАЦИОННЫЙ ИНСТИТУТ", font: FONT, size: 26, bold: true })],
}));
children.push(new Paragraph({
  alignment: AlignmentType.CENTER, spacing: { after: 600, line: LINE_15 },
  children: [new TextRun({ text: "(национальный исследовательский университет)", font: FONT, size: 24 })],
}));
children.push(new Paragraph({
  alignment: AlignmentType.CENTER, spacing: { before: 700, after: 200, line: LINE_15 },
  children: [new TextRun({ text: "Пояснение для построения", font: FONT, size: 38, bold: true })],
}));
children.push(new Paragraph({
  alignment: AlignmentType.CENTER, spacing: { after: 200, line: LINE_15 },
  children: [new TextRun({ text: "деталировки агрегата ИМРУВ", font: FONT, size: 32, bold: true })],
}));
children.push(new Paragraph({
  alignment: AlignmentType.CENTER, spacing: { after: 400, line: LINE_15 },
  children: [new TextRun({ text: "Методики, последовательность построения, проверка чертежей", font: FONT, size: 26, italic: true })],
}));
children.push(new Paragraph({
  alignment: AlignmentType.CENTER, spacing: { after: 800, line: LINE_15 },
  children: [new TextRun({ text: "по финальной редакции специальной части", font: FONT, size: 24 })],
}));
children.push(new Paragraph({
  alignment: AlignmentType.RIGHT, spacing: { before: 1000, after: 0, line: LINE_15 },
  children: [new TextRun({ text: "Выполнил: студент группы XXX-XXX Иванов И.И.", font: FONT, size: 24 })],
}));
children.push(new Paragraph({
  alignment: AlignmentType.RIGHT, spacing: { after: 0, line: LINE_15 },
  children: [new TextRun({ text: "Руководитель: доцент, к.т.н. Петров П.П.", font: FONT, size: 24 })],
}));
children.push(new Paragraph({
  alignment: AlignmentType.CENTER, spacing: { before: 800, line: LINE_15 },
  children: [new TextRun({ text: "Москва, 2026", font: FONT, size: 24 })],
}));
children.push(new Paragraph({ children: [new PageBreak()] }));

// ===== ВВЕДЕНИЕ =====
children.push(h1("ВВЕДЕНИЕ"));
children.push(p_body("Настоящий документ — руководство по построению деталейровки агрегата ИМРУВ в САПР и оформлению чертежей по ЕСКД. Он дополняет файл «Деталировка и расчёт узлов» (ИМРУВ_Деталировка_узлов.docx) и содержит: последовательность построения 3D-модели по узлам; методики выполнения чертежей (общий вид, разрезы, спецификация); правила простановки позиций и размеров; контрольные проверки; типовые ошибки и способы их избежать."));
children.push(p_body("Документ рассчитан на студента, выполняющего деталировку в КОМПАС-3D или SolidWorks с последующим оформлением чертежей по ГОСТ 2.104, ГОСТ 2.305, ГОСТ 2.307, ГОСТ 2.316."));

// ===== 1. ПОСЛЕДОВАТЕЛЬНОСТЬ ПОСТРОЕНИЯ 3D-МОДЕЛИ =====
children.push(h1("1 ПОСЛЕДОВАТЕЛЬНОСТЬ ПОСТРОЕНИЯ 3D-МОДЕЛИ"));
children.push(p_body("Модель строится «снизу вверх»: детали → подузлы → общая сборка. Каждый этап завершается контролем. Общее время построения — 25–30 часов."));

children.push(h2("1.1 Этап 1. Корпус (4 часа)"));
children.push(bullet("Создайте деталь «Корпус» (АК6). Эскиз основания 150×130 мм, выдавливание 117 мм;"));
children.push(bullet("Постройте фланец 160×150 мм, толщина 8 мм, на нижней плоскости;"));
children.push(bullet("Разместите 4 отверстия М6 на раме 140×130 мм;"));
children.push(bullet("Выберите внутреннюю полость 138×118×105 мм (стенки 6 мм);"));
children.push(bullet("Постройте среднюю перегородку на высоте 40 мм с окном Ø44 мм под стакан пружин;"));
children.push(bullet("Постройте направляющую втулку Ø12 H7 в дне;"));
children.push(bullet("Добавьте рёбра жёсткости 3 мм и бобышки под подшипники кардана;"));
children.push(bullet("Постройте кабельный ввод на боковой стенке."));

children.push(h2("1.2 Этап 2. Кардан (6 часов)"));
children.push(bullet("Деталь «Вилка тангажа» (30ХГСА): щёки 12 мм по оси X, цапфы Ø8 k6 по оси Y, общая высота 35 мм;"));
children.push(bullet("Деталь «Вилка крена» (30ХГСА): блок 50×44×20 мм, цапфы Ø8 k6 по оси X;"));
children.push(bullet("Деталь «Вал» (30ХГСА): ступенчатый вал Ø15 k6 под подшипники 6002, Ø20 k6 под рукоятку; общая длина 135 мм;"));
children.push(bullet("Соберите подузел «Кардан»: вилка тангажа в корпусе на подшипниках 608, вилка крена в щеках вилки тангажа на подшипниках 608, вал в блоке вилки крена на подшипниках 6002;"));
children.push(bullet("Проверьте пересечение осей в одной точке O (высота 95 мм от опорной плоскости)."));

children.push(h2("1.3 Этап 3. Механизм загрузки (6 часов)"));
children.push(bullet("Деталь «Плита» (30ХГСА): диск Ø84×20 мм, профиль рабочей поверхности по эллиптическому закону (продольное сечение a = 15,0 мм, Δ = 14,4 мм; поперечное a = 14,3 мм, Δ = 14,5 мм);"));
children.push(bullet("Деталь «Плунжер» (30ХГСА): цилиндр Ø12 g6, длина 45 мм, четыре площадки Ø6 мм на r = 28 мм;"));
children.push(bullet("Деталь «Стакан» (АК6): Ø42 H7, высота 45 мм, дно с отверстием под плунжер;"));
children.push(bullet("Пружины (60С2А): основная D = 34 мм, d = 3,2 мм, n = 6,3; резервная D = 24 мм, d = 2,2 мм, n = 6,5; по библиотеке КОМПАС-3D «Пружины»;"));
children.push(bullet("Соберите механизм: плита на кардане, плунжер в направляющей, пружины в стакане, демпфер внутри;"));
children.push(bullet("Проверьте ход: при наклоне ±22° плунжер опускается на 18,4 мм."));

children.push(h2("1.4 Этап 4. Рукоятка и скоба (4 часа)"));
children.push(bullet("Деталь «Рукоятка» (АК6): труба Ø36×1,5 мм, длина 140 мм, верхняя часть Ø28 мм;"));
children.push(bullet("Постройте скобу общего шага: качание на оси Ø9 мм, плечо 40 мм, ход ±12 мм;"));
children.push(bullet("Установите пружину кручения скобы (D = 12, d = 2,5, n = 4,3);"));
children.push(bullet("Добавьте гашетку радиосвязи и кнопку триммера;"));
children.push(bullet("Покрытие AG-4: внешняя облицовка толщиной 2 мм с рифлением 0,4 мм."));

children.push(h2("1.5 Этап 5. Узлы «подшипник + датчик» (3 часа)"));
children.push(bullet("Деталь «Крышка подшипника» (АК6): фланец под 6002 или 608, гнездо под плату 8×8 или 10×10 мм;"));
children.push(bullet("Магнит Ø6×2,5 мм (NdFeB N42) на торце вала/цапфы, посадка с клеем;"));
children.push(bullet("Плата датчика A1335 или AS5048A в гнезде крышки;"));
children.push(bullet("Зазор магнит–датчик 1,5 мм;"));
children.push(bullet("Соберите 5 узлов: 2 на валу, 2 на цапфах кардана, 1 на оси скобы."));

children.push(h2("1.6 Этап 6. Электронный блок (2 часа)"));
children.push(bullet("Плата 60×40 мм с STM32H743, MCP2517FD, DC/DC;"));
children.push(bullet("Разъём CAN FD на боковой стенке корпуса;"));
children.push(bullet("Установите блок в основание агрегата."));

// ===== 2. ВЫПОЛНЕНИЕ ЧЕРТЕЖЕЙ =====
children.push(h1("2 ВЫПОЛНЕНИЕ ЧЕРТЕЖЕЙ ПО ЕСКД"));

children.push(h2("2.1 Лист 1. Общий вид"));
children.push(p_body("Формат А3 (420×297), масштаб 1:2. Основная надпись по ГОСТ 2.104 (форма 1, 185×55 мм)."));
children.push(bullet("Главный вид (спереди): корпус 150×117, фланец 160, рукоятка Ø32 (Ø36 на виде сверху), высота 276;"));
children.push(bullet("Вид сверху: 160×150, рукоятка Ø32, скоба;"));
children.push(bullet("Вид слева: 150×117, рукоятка;"));
children.push(bullet("Изометрия в правом нижнем углу (без масштаба);"));
children.push(bullet("Позиции 1–15 с линиями-выносками;"));
children.push(bullet("Размеры: габаритные (276, 160, 150), присоединительные (4×М6, рама 140×130), диаметры (Ø32, Ø24);"));
children.push(bullet("Линии сечения А-А и Б-Б со стрелками и буквами."));

children.push(h2("2.2 Лист 2. Продольный разрез А-А"));
children.push(p_body("Разрез по горизонтальной плоскости через ось вала. Штриховка: корпус — под 45° (АК6), кардан — под 135° (30ХГСА), пружины — не штрихуются."));
children.push(bullet("Корпус в разрезе с фланцем и перегородкой;"));
children.push(bullet("Стакан пружин Ø42 с основной D34 и резервной D24 пружинами;"));
children.push(bullet("Плунжер Ø12 с площадками;"));
children.push(bullet("Плита Ø84×20 с профилем;"));
children.push(bullet("Кардан: вилки, вал Ø20/Ø15, подшипники 6002 (2 шт);"));
children.push(bullet("Крышки подшипников с датчиками;"));
children.push(bullet("Рукоятка Ø36 со скобой и пружиной кручения;"));
children.push(bullet("Позиции 1–20;"));
children.push(bullet("Размеры: 160, 150, 117, 276, Ø84, Ø34, Ø24, 45, 20."));

children.push(h2("2.3 Лист 3. Поперечный разрез Б-Б + узел I"));
children.push(p_body("Разрез по вертикальной плоскости через ось кардана. Справа — выносной элемент узла I «подшипник + датчик» в масштабе 2:1."));
children.push(bullet("Корпус в разрезе 150×130;"));
children.push(bullet("Внешняя вилка с цапфами Ø8 и подшипниками 608 (2 шт);"));
children.push(bullet("Внутренняя вилка с цапфами по оси X и подшипниками 608 (2 шт);"));
children.push(bullet("Вал Ø15/Ø20 в центре;"));
children.push(bullet("Узел I: подшипник 608, магнит Ø6×2,5, крышка, плата A1335, зазор 1,5 мм;"));
children.push(bullet("Обозначение узла I кружком с линией-выноской;"));
children.push(bullet("Размеры: 150, 130, Ø22, Ø20."));

children.push(h2("2.4 Лист 4. Спецификация"));
children.push(p_body("Таблица по ГОСТ 2.106: 27 позиций, 5 граф (Поз., Обозначение, Наименование, Кол., Примечание)."));
children.push(bullet("Позиции 1–14 — оригинальные детали (обозначение ИМРУВ.463131.001.XX);"));
children.push(bullet("Позиции 15–18 — покупные изделия (подшипники, датчики);"));
children.push(bullet("Позиции 19–27 — прочие детали и крепёж;"));
children.push(bullet("Примечание — материал и ГОСТ;"));
children.push(bullet("Внизу: «Итого: 27 позиций», «Масса: 2,8 кг»."));

// ===== 3. ПРАВИЛА ПРОСТАНОВКИ =====
children.push(h1("3 ПРАВИЛА ПРОСТАНОВКИ ПОЗИЦИЙ И РАЗМЕРОВ"));

children.push(h2("3.1 Позиции"));
children.push(bullet("Позиции — в кружках Ø9–10 мм по ГОСТ 2.316, с линией-выноской, заканчивающейся точкой на детали;"));
children.push(bullet("Линии-выноски не должны пересекаться между собой и с размерными линиями;"));
children.push(bullet("Позиции располагаются вне контура вида, группами, параллельно основной надписи;"));
children.push(bullet("Нумерация — по часовой стрелке, начиная с левого верхнего угла;"));
children.push(bullet("Одинаковые позиции — один раз, с указанием количества в спецификации."));

children.push(h2("3.2 Размеры"));
children.push(bullet("Габаритные размеры — снаружи контура, на наибольшем удалении;"));
children.push(bullet("Присоединительные размеры (отверстия, рама) — на том виде, где они видны;"));
children.push(bullet("Диаметры — знак Ø перед числом, на том виде, где окружность видна;"));
children.push(bullet("Размеры не должны пересекаться с линиями-выносками позиций;"));
children.push(bullet("Шаг 5–7 мм между параллельными размерными линиями;"));
children.push(bullet("Высота размерных чисел 3,5–5 мм (для А3)."));

children.push(h2("3.3 Штриховка разрезов"));
children.push(bullet("АК6 — под 45°, шаг 2–3 мм;"));
children.push(bullet("30ХГСА — под 135° или 45° с шагом 1–2 мм;"));
children.push(bullet("Бронза — под 45° в другую сторону;"));
children.push(bullet("Резина — не штрихуется (заливка или сетка);"));
children.push(bullet("Пружины, подшипники, датчики — не штрихуются."));

// ===== 4. КОНТРОЛЬ =====
children.push(h1("4 КОНТРОЛЬ ПОСТРОЕНИЯ"));

children.push(h2("4.1 Проверка модели"));
children.push(bullet("МЦХ: масса 2,8 кг (±5 %), центр масс 60 мм над опорной плоскостью;"));
children.push(bullet("Габариты: 276×160×150 мм;"));
children.push(bullet("Точка O на высоте 95 мм;"));
children.push(bullet("Пересечения деталей: анализ коллизий — 0 пересечений;"));
children.push(bullet("Хода: ±22°/±20°/±15°/±12 мм — без столкновений."));

children.push(h2("4.2 Проверка чертежей"));
children.push(bullet("Соответствие ГОСТ 2.104 (рамка, штамп);"));
children.push(bullet("Соответствие ГОСТ 2.305 (разрезы, виды);"));
children.push(bullet("Соответствие ГОСТ 2.307 (размеры);"));
children.push(bullet("Все позиции из спецификации показаны на чертеже;"));
children.push(bullet("Все размеры читаемы, не пересекаются;"));
children.push(bullet("Штриховка соответствует материалам."));

// ===== 5. ТИПОВЫЕ ОШИБКИ =====
children.push(h1("5 ТИПОВЫЕ ОШИБКИ И СПОСОБЫ ИХ ИЗБЕЖАНИЯ"));
children.push(makeTable([
  [{t:"Ошибка", opts:{bold:true}}, {t:"Причина", opts:{bold:true}}, {t:"Исправление", opts:{bold:true}}],
  ["Позиции вне рамки", "Выноски слишком длинные", "Укоротить выноски, разместить позиции ближе"],
  ["Пересечение выносок", "Позиции с разных сторон", "Сгруппировать позиции по сторонам"],
  ["Наложение размеров", "Размеры на одном уровне", "Распределить по уровням с шагом 5–7 мм"],
  ["Штриховка за контуром", "Неточная обрезка", "Проверить границы штриховки"],
  ["Несоответствие материалов", "Штриховка одинаково", "Назначить разные углы/шаги"],
  ["Отсутствует спецификация", "Не построена", "Построить по ГОСТ 2.106"],
  ["МЦХ не совпадает", "Не назначены материалы", "Назначить материалы всем деталям"],
]));
children.push(caption("Таблица 5.1 — Типовые ошибки и исправления"));

// ===== 6. ФАЙЛЫ =====
children.push(h1("6 КОМПЛЕКТ ФАЙЛОВ"));
children.push(makeTable([
  [{t:"Файл", opts:{bold:true}}, {t:"Содержание", opts:{bold:true}}],
  ["ИМРУВ_Деталировка_узлов.docx", "Полный документ: расчёты, материалы, чертежи, спецификация"],
  ["ИМРУВ_Деталировка_узлов.pdf", "PDF-версия для печати"],
  ["ИМРУВ_Пояснение_для_построения.docx", "Настоящий файл — методика построения"],
  ["list1_obshchiy_vid.png", "Чертёж лист 1 — общий вид"],
  ["list2_razrez_AA.png", "Чертёж лист 2 — разрез А-А"],
  ["list3_razrez_BB.png", "Чертёж лист 3 — разрез Б-Б + узел I"],
  ["list4_specifikaciya.png", "Чертёж лист 4 — спецификация"],
]));
children.push(caption("Таблица 6.1 — Комплект файлов деталировки"));

// ===== СБОРКА =====
const footer = new Footer({
  children: [new Paragraph({
    alignment: AlignmentType.CENTER,
    children: [new TextRun({ children: [PageNumber.CURRENT], font: FONT, size: SZ_FOOT })],
  })],
});

const doc = new Document({
  styles: {
    default: {
      document: {
        run: { font: FONT, size: SZ_BODY, color: "000000" },
        paragraph: { spacing: { line: LINE_15 } },
      },
      heading1: {
        run: { font: FONT, size: SZ_H1, bold: true, color: "000000" },
        paragraph: { alignment: AlignmentType.CENTER, spacing: { before: 360, after: 240, line: LINE_15 } },
      },
      heading2: {
        run: { font: FONT, size: SZ_H2, bold: true, color: "000000" },
        paragraph: { spacing: { before: 300, after: 180, line: LINE_15 } },
      },
      heading3: {
        run: { font: FONT, size: SZ_H3, bold: true, color: "000000" },
        paragraph: { spacing: { before: 240, after: 120, line: LINE_15 } },
      },
    },
  },
  sections: [{
    properties: {
      page: {
        size: { width: 11906, height: 16838 },
        margin: { top: 1440, bottom: 1440, left: 1701, right: 1134, header: 720, footer: 720 },
      },
    },
    footers: { default: footer },
    children: children,
  }],
});

Packer.toBuffer(doc).then(buf => {
  fs.writeFileSync("/home/z/my-project/download/ИМРУВ_Пояснение_для_построения.docx", buf);
  console.log("OK: ИМРУВ_Пояснение_для_построения.docx (" + buf.length + " bytes)");
});
