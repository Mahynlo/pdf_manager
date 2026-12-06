// «Crear PDF»: las plantillas, escritas como JSON5 legible (claves sin comillas, comillas simples).
// Los textos de dentro están en el catálogo de cada idioma (t.create.templates).
import { t } from '$texts';

const T = t.create.templates;

export type TemplateKey = keyof typeof T;
export const TEMPLATE_KEYS = Object.keys(T) as TemplateKey[];

const KEY = /^[A-Za-z_$][\w$]*$/;
const WIDTH = 72;

/** `value` como JSON5: en una línea si cabe, si no, un elemento por línea. */
export function toJson5(value: unknown, indent = ''): string {
  const inline = oneLine(value);
  if (inline.length + indent.length <= WIDTH || typeof value !== 'object' || value === null) return inline;
  const inner = `${indent}  `;
  if (Array.isArray(value)) return `[\n${value.map((item) => `${inner}${toJson5(item, inner)},`).join('\n')}\n${indent}]`;
  const entries = Object.entries(value).map(([k, v]) => `${inner}${key(k)}: ${toJson5(v, inner)},`);
  return `{\n${entries.join('\n')}\n${indent}}`;
}

function oneLine(value: unknown): string {
  if (typeof value === 'string') return `'${value.replace(/\\/g, '\\\\').replace(/'/g, "\\'").replace(/\n/g, '\\n')}'`;
  if (Array.isArray(value)) return `[${value.map(oneLine).join(', ')}]`;
  if (typeof value === 'object' && value !== null) {
    const entries = Object.entries(value).map(([k, v]) => `${key(k)}: ${oneLine(v)}`);
    return entries.length ? `{ ${entries.join(', ')} }` : '{}';
  }
  return String(value);
}

const key = (name: string) => (KEY.test(name) ? name : oneLine(name));

/** El código de la plantilla `name`. */
export function template(name: TemplateKey): string {
  return `${COMMENT}\n${toJson5(BUILD[name]())}\n`;
}

const COMMENT = '// pdfmake: https://pdfmake.github.io/docs/';

const BUILD: Record<TemplateKey, () => unknown> = {
  welcome: () => {
    const W = T.welcome;
    return {
      info: { title: W.title },
      pageSize: 'A4',
      pageMargins: [50, 50, 50, 60],
      footer: { text: W.footer, alignment: 'center', fontSize: 9, color: '#64748B', margin: [0, 20, 0, 0] },
      content: [
        { text: W.title, style: 'title' },
        { text: W.intro, margin: [0, 0, 0, 12] },
        { text: W.listTitle, bold: true },
        { ul: W.list, margin: [0, 4, 0, 16] },
        { text: W.tableTitle, style: 'heading' },
        {
          table: { headerRows: 1, widths: ['*', 'auto', 'auto'], body: W.table.map((row, i) => (i === 0 ? row.map((text) => ({ text, bold: true })) : row)) },
          layout: 'lightHorizontalLines',
          margin: [0, 0, 0, 16],
        },
        { columns: [{ text: W.left, italics: true }, { text: W.right, alignment: 'right', color: '#2563EB' }], columnGap: 20 },
      ],
      styles: {
        title: { fontSize: 22, bold: true, color: '#1E3A8A', margin: [0, 0, 0, 10] },
        heading: { fontSize: 14, bold: true, margin: [0, 0, 0, 6] },
      },
      defaultStyle: { font: 'Roboto', fontSize: 11 },
    };
  },
  letter: () => {
    const L = T.letter;
    return {
      info: { title: L.name },
      pageSize: 'A4',
      pageMargins: [70, 60, 70, 60],
      content: [
        { text: L.sender, margin: [0, 0, 0, 30] },
        { text: L.recipient, margin: [260, 0, 0, 30] },
        { text: L.place, alignment: 'right', margin: [0, 0, 0, 20] },
        { text: L.subject, bold: true, margin: [0, 0, 0, 20] },
        { text: L.greeting, margin: [0, 0, 0, 12] },
        ...L.body.map((text) => ({ text, alignment: 'justify', margin: [0, 0, 0, 10] })),
        { text: L.closing, margin: [0, 20, 0, 50] },
        { text: L.sender.split('\n')[0] },
      ],
      defaultStyle: { font: 'Times', fontSize: 12, lineHeight: 1.25 },
    };
  },
  invoice: () => {
    const I = T.invoice;
    const totals = [I.subtotal, I.tax, I.total].map((label, i) => [
      { text: label, colSpan: 3, alignment: 'right', bold: i === 2 }, '', '', { text: I.amounts[i], alignment: 'right', bold: i === 2 },
    ]);
    return {
      info: { title: `${I.heading} ${I.number}` },
      pageSize: 'A4',
      content: [
        {
          columns: [
            { text: I.from },
            { stack: [{ text: I.heading, style: 'heading' }, I.number, I.date], alignment: 'right' },
          ],
          margin: [0, 0, 0, 30],
        },
        { text: I.to, margin: [0, 0, 0, 24] },
        {
          table: {
            headerRows: 1,
            widths: ['*', 'auto', 'auto', 'auto'],
            body: [
              I.columns.map((text) => ({ text, bold: true, color: 'white', fillColor: '#0D9488' })),
              ...I.rows.map(([concept, ...numbers]) => [concept, ...numbers.map((text) => ({ text, alignment: 'right' }))]),
              ...totals,
            ],
          },
          layout: 'lightHorizontalLines',
        },
        { text: I.note, italics: true, color: '#64748B', margin: [0, 24, 0, 0] },
      ],
      styles: { heading: { fontSize: 24, bold: true, color: '#0D9488' } },
      defaultStyle: { font: 'Helvetica', fontSize: 10 },
    };
  },
  report: () => {
    const R = T.report;
    return {
      info: { title: R.title },
      pageSize: 'A4',
      footer: { text: R.footer, alignment: 'right', fontSize: 9, margin: [0, 20, 40, 0] },
      content: [
        { text: R.title, style: 'title' },
        { toc: { title: { text: R.toc, style: 'heading' } } },
        ...R.sections.flatMap((section, i) => [
          { text: `${i + 1}. ${section}`, style: 'heading', tocItem: true, pageBreak: 'before' },
          { text: R.paragraph, alignment: 'justify' },
        ]),
      ],
      styles: {
        title: { fontSize: 26, bold: true, alignment: 'center', margin: [0, 120, 0, 60] },
        heading: { fontSize: 16, bold: true, margin: [0, 0, 0, 10] },
      },
    };
  },
};
