// Генерация раздела диплома "АГРЕГАТ" (продолжение спецчасти ИМРУВ)
// Формат: российский академический (ГОСТ 7.32-2017), Times New Roman, A4
const {
  Document, Packer, Paragraph, TextRun, Header, Footer, Table, TableRow, TableCell,
  AlignmentType, HeadingLevel, PageNumber, PageBreak, WidthType, BorderStyle,
  ShadingType, VerticalAlign, LevelFormat, convertInchesToTwip, TabStopType, TabStopPosition
} = require("docx");
const fs = require("fs");

// ---------- Палитра / шрифты (академический чёрный) ----------
const FONT = { ascii: "Times New Roman", cs: "Times New Roman", eastAsia: "Times New Roman" };
const SZ_BODY = 28;   // 14 pt
const SZ_H1   = 32;   // 16 pt
const SZ_H2   = 28;   // 14 pt bold
const SZ_H3   = 28;   // 14 pt bold
const SZ_TBL  = 24;   // 12 pt
const SZ_CAP  = 24;   // 12 pt caption
const SZ_FOOT = 20;   // 10 pt
const INDENT  = 709;  // 1.25 см
const LINE_15 = 360;  // 1.5 интервал

// ---------- Хелперы ----------
function p_body(text, opts = {}) {
  const runs = Array.isArray(text) ? text : [new TextRun({ text, font: FONT, size: SZ_BODY })];
  return new Paragraph({
    alignment: opts.align || AlignmentType.JUSTIFIED,
    indent: opts.noIndent ? undefined : { firstLine: INDENT },
    spacing: { line: LINE_15, before: opts.before || 0, after: opts.after || 0 },
    children: runs,
  });
}
function p_runs(parts, opts = {}) {
  // parts: массив [text, {bold,italic}] или просто строки
  const runs = parts.map(p => {
    if (typeof p === "string") return new TextRun({ text: p, font: FONT, size: SZ_BODY });
    return new TextRun({ text: p.t, font: FONT, size: SZ_BODY, bold: p.b, italic: p.i, subScript: p.sub, superScript: p.sup });
  });
  return new Paragraph({
    alignment: opts.align || AlignmentType.JUSTIFIED,
    indent: opts.noIndent ? undefined : { firstLine: INDENT },
    spacing: { line: LINE_15, before: opts.before || 0, after: opts.after || 0 },
    children: runs,
  });
}
function h1(text) {
  return new Paragraph({
    heading: HeadingLevel.HEADING_1,
    alignment: AlignmentType.CENTER,
    spacing: { before: 360, after: 240, line: LINE_15 },
    children: [new TextRun({ text, font: FONT, size: SZ_H1, bold: true })],
  });
}
function h2(text) {
  return new Paragraph({
    heading: HeadingLevel.HEADING_2,
    alignment: AlignmentType.LEFT,
    spacing: { before: 300, after: 180, line: LINE_15 },
    children: [new TextRun({ text, font: FONT, size: SZ_H2, bold: true })],
  });
}
function h3(text) {
  return new Paragraph({
    heading: HeadingLevel.HEADING_3,
    alignment: AlignmentType.LEFT,
    spacing: { before: 240, after: 120, line: LINE_15 },
    children: [new TextRun({ text, font: FONT, size: SZ_H3, bold: true })],
  });
}
function caption(text) {
  return new Paragraph({
    alignment: AlignmentType.CENTER,
    spacing: { before: 120, after: 180, line: LINE_15 },
    children: [new TextRun({ text, font: FONT, size: SZ_CAP, italic: true })],
  });
}
function formula(text) {
  return new Paragraph({
    alignment: AlignmentType.CENTER,
    spacing: { before: 120, after: 120, line: LINE_15 },
    children: [new TextRun({ text, font: FONT, size: SZ_BODY, italic: true })],
  });
}
function bullet(text, level = 0) {
  return new Paragraph({
    alignment: AlignmentType.JUSTIFIED,
    indent: { left: 720 + level * 360, hanging: 360 },
    spacing: { line: LINE_15 },
    children: [
      new TextRun({ text: "— ", font: FONT, size: SZ_BODY }),
      ...(Array.isArray(text) ? text : [new TextRun({ text, font: FONT, size: SZ_BODY })]),
    ],
  });
}

// ---------- Таблица ----------
const BORDER = { style: BorderStyle.SINGLE, size: 4, color: "000000" };
const ALL_BORDERS = { top: BORDER, bottom: BORDER, left: BORDER, right: BORDER };
function cell(text, opts = {}) {
  const runs = (Array.isArray(text) ? text : [text]).map(t => {
    if (typeof t === "string") return new TextRun({ text: t, font: FONT, size: opts.size || SZ_TBL, bold: opts.bold });
    return new TextRun({ text: t.t, font: FONT, size: opts.size || SZ_TBL, bold: t.b || opts.bold, italic: t.i });
  });
  return new TableCell({
    width: opts.width ? { size: opts.width, type: WidthType.DXA } : undefined,
    verticalAlign: VerticalAlign.CENTER,
    shading: opts.head ? { type: ShadingType.CLEAR, fill: "E8E8E8", color: "auto" } : undefined,
    margins: { top: 60, bottom: 60, left: 80, right: 80 },
    children: [new Paragraph({
      alignment: opts.align || AlignmentType.LEFT,
      spacing: { line: 276 },
      children: runs,
    })],
  });
}
function makeTable(rows, widths) {
  // rows: массив массивов ячеек (строка = массив строк или объектов {t,opts})
  const trows = rows.map((r, ri) => new TableRow({
    tableHeader: ri === 0,
    cantSplit: true,
    children: r.map((c, ci) => {
      if (c && typeof c === "object" && c.t !== undefined) {
        return cell(c.t, { ...c.opts, width: widths ? widths[ci] : undefined, head: ri === 0 });
      }
      return cell(c, { width: widths ? widths[ci] : undefined, head: ri === 0 });
    }),
  }));
  return new Table({
    width: { size: 100, type: WidthType.PERCENTAGE },
    borders: { top: BORDER, bottom: BORDER, left: BORDER, right: BORDER,
               insideHorizontal: BORDER, insideVertical: BORDER },
    rows: trows,
  });
}
function spacer() { return new Paragraph({ spacing: { line: LINE_15 }, children: [] }); }

// =====================================================================
// СОДЕРЖАНИЕ ДОКУМЕНТА
// =====================================================================
const children = [];

// --- Титульная страница раздела ---
children.push(new Paragraph({
  alignment: AlignmentType.CENTER, spacing: { before: 1200, after: 0, line: LINE_15 },
  children: [new TextRun({ text: "МИНИСТЕРСТВО НАУКИ И ВЫСШЕГО ОБРАЗОВАНИЯ РОССИЙСКОЙ ФЕДЕРАЦИИ", font: FONT, size: 24, bold: true })],
}));
children.push(new Paragraph({
  alignment: AlignmentType.CENTER, spacing: { after: 0, line: LINE_15 },
  children: [new TextRun({ text: "МОСКОВСКИЙ АВИАЦИОННЫЙ ИНСТИТУТ", font: FONT, size: 26, bold: true })],
}));
children.push(new Paragraph({
  alignment: AlignmentType.CENTER, spacing: { after: 0, line: LINE_15 },
  children: [new TextRun({ text: "(национальный исследовательский университет)", font: FONT, size: 24 })],
}));
children.push(new Paragraph({
  alignment: AlignmentType.CENTER, spacing: { after: 0, line: LINE_15 },
  children: [new TextRun({ text: "Факультет аэрокосмических систем", font: FONT, size: 24 })],
}));
children.push(new Paragraph({
  alignment: AlignmentType.CENTER, spacing: { after: 600, line: LINE_15 },
  children: [new TextRun({ text: "Кафедра проектирования авиационных систем", font: FONT, size: 24 })],
}));
children.push(new Paragraph({
  alignment: AlignmentType.CENTER, spacing: { before: 800, after: 200, line: LINE_15 },
  children: [new TextRun({ text: "Агрегат", font: FONT, size: 40, bold: true })],
}));
children.push(new Paragraph({
  alignment: AlignmentType.CENTER, spacing: { after: 400, line: LINE_15 },
  children: [new TextRun({ text: "(продолжение специальной части)", font: FONT, size: 28, italic: true })],
}));
children.push(new Paragraph({
  alignment: AlignmentType.CENTER, spacing: { after: 200, line: LINE_15 },
  children: [new TextRun({ text: "на тему:", font: FONT, size: 26 })],
}));
children.push(new Paragraph({
  alignment: AlignmentType.CENTER, spacing: { after: 200, line: LINE_15 },
  children: [new TextRun({ text: "«Исследование и обоснование эргономических параметров", font: FONT, size: 26, italic: true })],
}));
children.push(new Paragraph({
  alignment: AlignmentType.CENTER, spacing: { after: 200, line: LINE_15 },
  children: [new TextRun({ text: "интегральной многоосевой ручки управления вертолётом", font: FONT, size: 26, italic: true })],
}));
children.push(new Paragraph({
  alignment: AlignmentType.CENTER, spacing: { after: 800, line: LINE_15 },
  children: [new TextRun({ text: "ИМРУВ для Ка-226Т»", font: FONT, size: 26, italic: true })],
}));
children.push(new Paragraph({
  alignment: AlignmentType.RIGHT, spacing: { before: 1200, after: 0, line: LINE_15 },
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

module.exports = { children, h1, h2, h3, p_body, p_runs, bullet, caption, formula, makeTable, spacer,
  FONT, SZ_BODY, SZ_H1, SZ_H2, SZ_H3, SZ_TBL, SZ_FOOT, INDENT, LINE_15,
  Document, Packer, Paragraph, TextRun, Header, Footer, AlignmentType, HeadingLevel,
  PageNumber, PageBreak, WidthType, fs };
