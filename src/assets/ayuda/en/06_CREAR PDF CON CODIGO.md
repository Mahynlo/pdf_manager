# :file-code: Create PDF with code

Write a document as **pdfmake** code and watch it as you type: letters, invoices, reports with a table of contents, tables… When it is ready, open it in the viewer to save, annotate or sign it.

Open it from the **Create PDF with code** card on Home or from the main menu.


## The tab

* **On the left, the code.** It colours each part, suggests pdfmake properties as you type (`Ctrl+Space` shows them) and marks errors on their line.
* **On the right, the preview.** It updates by itself when you stop typing. It shows the first 30 pages.
* **Templates:** getting started, letter, invoice and report with contents. Loading one replaces the code; `Ctrl+Z` brings it back.
* **Insert image:** choose an image and it is written into the code at the cursor. The editor shows it as a label (“🖼 image · 34 KB”) instead of its very long text.
* **pdfmake reference:** opens the pdfmake documentation in the browser.
* **Open in the viewer:** opens the PDF as a new document. Save it there with **Save as**, and annotate, sign, protect it with a password…

On a phone, the code and the preview are in two tabs.

The code is remembered on this device: it is still there when you open the tab again.


## How to write it

The code is **JSON5**: an object with the document content and options. It accepts comments (`//`), single quotes, unquoted names and a trailing comma.

```
{
  info: { title: 'My letter' },     // the title is also the PDF name
  pageSize: 'A4',
  content: [
    { text: 'Hello', fontSize: 20, bold: true },
    'A normal paragraph.',
    { ul: ['One', 'Two'] },
  ],
  footer: { text: 'Page {page} of {pages}', alignment: 'center' },
}
```

The most used:

| To add | Write |
|---|---|
| A paragraph | `'text'` or `{ text: 'text', bold: true, color: '#1E40AF' }` |
| Named styles | `styles: { heading: { fontSize: 18 } }` and `{ text: '…', style: 'heading' }` |
| Lists | `{ ul: [...] }` (bullets) or `{ ol: [...] }` (numbered) |
| Tables | `{ table: { headerRows: 1, widths: ['*', 'auto'], body: [[…], […]] } }` |
| Columns | `{ columns: ['left', 'right'] }` |
| Page break | `{ text: '…', pageBreak: 'before' }` |
| Table of contents | `{ toc: { title: { text: 'Contents' } } }` and `tocItem: true` on each heading |
| Page number | `{page}` and `{pages}` in `header` or `footer` |
| Font | `defaultStyle: { font: 'Times' }`: **Roboto** (the default), **Helvetica**, **Times** or **Courier** |

Everything else is in the pdfmake reference.


## What you cannot do

* **JavaScript code:** only data. pdfmake accepts functions (for example, a different footer on each page), but here the code is never run, for security. For the page number there are `{page}` and `{pages}`.
* **Images or fonts from the internet:** nothing is downloaded. Add images with **Insert image**; they go inside the code.
* **Other fonts:** only the four in the table.


## If something goes wrong

* **Syntax error** (a missing comma, quote, brace…): below the code you see the line and column, and the spot is underlined in red. **Go to the error** moves the cursor there. The preview keeps the last correct version, dimmed.
* **pdfmake could not create the PDF:** the code is valid but something does not fit, for example a font that does not exist or a misspelt style name. The pdfmake message says what.
* **It takes too long:** a very long document or very large images. It stops after 30 seconds.
