# :scan-search: Search, OCR and redaction

Find text, read the text of a scanned document and hide data permanently. It's all in the viewer's side panel.

## Searching the document

Press `Ctrl+F` or the magnifying glass in the side panel.

![The search panel with results](/ayuda_img/panel-buscar.png)

* Type what you're looking for: the results appear grouped by page, with the surrounding text highlighted. Click one to go to it.
* **Aa** matches case; **ab** searches whole words only.
* The arrows, or `F3` and `Shift+F3`, go to the next and previous match.
* The **scissors** send what you're searching for to **Redaction**, to hide it in the whole document.

> **Tip:** You can also select text on the page and choose **Search the document** in the bar that appears.

## Outline

Shows the PDF's **bookmarks** (its chapters and sections, if the document has them). Click one to go to that part; the arrow expands its subsections.

## OCR: reading the text of a scan

A scanned PDF or one made from photos is an image: its text can't be selected or copied. **OCR** (text recognition) reads it.

![The OCR panel](/ayuda_img/panel-ocr.png)

* At the top it shows the page **type**: *Digital* (it already has text) or scanned.
* **Process Current Page:** recognizes the text of the page you're viewing.
* **Crop:** drag a rectangle on the page to recognize only that area.
* **Orient:** detects whether the page is sideways or upside down and straightens it.
* **Document:** recognizes all pages, only even or odd pages, or a range like `1-5, 8`. When it finishes you can copy the text or save it as **.txt**.
* **Show text boxes on the canvas:** marks each piece of recognized text on the page.
* The **extracted text** appears below; the button in the corner copies it.

> **Note:** OCR runs on your device, without sending anything to the internet. If the installer didn't include its models, they're downloaded only once, the first time you use it.

## Redaction: hiding data for good

Redaction **deletes** the text and images underneath and puts a colored box on top. It isn't an annotation that can be removed: the data disappears from the file.

![The redaction panel](/ayuda_img/panel-censura.png)

1. **Type** a word, a phrase or a regular expression and press `Enter`: all its occurrences are marked.
    * **Aa** matches case; **W** searches whole words.
    * The **lightning bolt** offers ready-made patterns: IDs, email addresses, cards, phone numbers…
2. Turn on **Search OCR layers** if the document is scanned.
3. **Mark text or an area on the page:** drag over text or around an area (a photo, a signature) to mark it by hand. `Esc` finishes.
4. The **redaction list** shows each term with its marks: click one to see them on the page, or remove it with the trash can.
5. Choose the box **color**.
6. Click **Apply redaction to the document** and confirm.

> **Important:** Redaction can't be undone once saved. The redacted document is saved as a **copy** (Save PDF as…), so you keep the original.

**Redaction profiles:** if you often hide the same data, save the list as a profile (floppy disk icon) and load it another day. The gear opens the profile manager to create, rename or delete them.

> **Tip:** You can also send to redaction the text you select on the page or what you search for in the **Search** panel.
