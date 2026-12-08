# :file-code: Create PDF with code

Write a document as **pdfmake** code, or build it with the **Design** panel without writing code, and watch it as you go: letters, invoices, reports with a table of contents, tables… When it is ready, open it in the viewer to save, annotate or sign it.

Open it from the **Create PDF with code** card on Home or from the main menu.

> **Beta:** this tool is new and not fully tested yet, which is why it carries the **Beta** label. Save the code often (**File → Save**) and check the PDF in the viewer before using it. If something goes wrong, report it on the project's GitHub page (Issues) with the code that causes it.


## The tab

* **Code | Design:** how you edit the document, with code or with the Design panel (see below). The code colours each part, suggests pdfmake properties as you type (`Ctrl+Space` shows them) and marks errors on their line.
* **The preview:** to the right of the code, or in the middle with the Design panel. It updates by itself when you stop typing. It shows the first 30 pages.
* **The dividers** between panels can be dragged to resize them (or moved with the arrow keys); double-click restores the usual size. The size is remembered.
* **File:**
  * **New blank document:** an empty A4 page, to start from scratch (with the **Design** panel you don’t need to write code).
  * **Open code…:** a `.json5` (or `.json`) file saved before.
  * **Save code** (`Ctrl+S`): saves the code as a `.json5` file, to keep editing it another day or send it to someone. The first time it asks where; after that it saves to the same file. **Save code as…** (`Ctrl+Shift+S`) saves a copy with another name.

  The file name shows in the bar; with a **•** in front, it has changes not saved to the file.
* **Templates:** getting started, letter, invoice and report with contents. Loading one replaces the code; `Ctrl+Z` brings it back.
* **Insert image:** choose an image and it is written into the code at the cursor (with the Design panel showing, it is added below the selected block). The editor shows it as a label (“🖼 image · 34 KB”) instead of its very long text.
* **pdfmake reference:** opens the pdfmake documentation in the browser.
* **Open in the viewer:** opens the PDF as a new document. Save it there with **Save as**, and annotate, sign, protect it with a password…

On a phone, the code, the design and the preview are in three tabs. **Design** shows the structure; tap a block and its properties fill the screen, and **‹ Structure** goes back to the list.

The code is remembered on this device: it is still there when you open the tab again. If it is too big to remember (with many images), a warning asks you to save it with **Save code** so you don’t lose it.

> **Tip:** New, Open and the templates replace the code; `Ctrl+Z` brings it back.

## The Design panel

With **Design** you edit the document without writing code. It is the same document: what you change here is written into the code, and what you write in the code shows up here. Switch between them whenever you like.

* **Structure** (left): the page and the blocks of the document, in order: headings, paragraphs, images, lists, tables, columns, page breaks… Blocks inside columns or a group are listed below them, indented.
* **Add:** a heading, a paragraph, an image, a list, a table, columns or a page break, below the selected block. A page break always goes outside columns and groups (inside them it would do nothing).
* **Move up, Move down, Duplicate and Delete** the selected block.
* **Properties** (right), in sections you fold by clicking their title (folded sections stay folded for other blocks), depending on the block:
  * **text:** the content, style, size, bold, italic, underline, colour and alignment;
  * **image:** replace it, its width and alignment;
  * **list:** the items (one per line) and whether it is numbered;
  * **table:** the cells, adding or removing rows and columns, header rows and borders;
  * for all of them: margins and whether it starts on a new page.
* **Page and document:** the PDF title and author, paper size, orientation, margins, font, font size, header and footer (with `{page}` and `{pages}` for the page number).

In a narrower window, the structure sits above the properties and the preview is on the right.

Numbers can be written with a comma or a point (`12,5` or `12.5`). If what you type isn’t a number, the field goes back to what it had.

When you switch from **Code** to **Design**, the block where the cursor was is selected; when you go back, the selected block is highlighted in the code. **Ctrl+Z** (in the code) also undoes what you did in the panel.

Comments and the order of the code are kept: the panel only changes the piece you edit. What the panel can’t edit (text with pieces in different styles, a drawing, a table of contents…) is changed in the code with **Show in the code**. If the code has a syntax error, the panel waits until it is fixed.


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
