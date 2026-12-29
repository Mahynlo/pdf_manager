# :circle-help: Frequently asked questions

Quick answers to the most common questions.

## Where are my annotations saved?

Inside the PDF itself, when you press `Ctrl+S` or **Save PDF as…**. There are no separate files: if you send the PDF, the annotations go with it.

## Can I open a password-protected PDF?

Yes. When you open it, the application asks you for it. To remove the protection permanently, use [Security](ayuda:seguridad).

## Can I open several PDFs at once?

Yes. Each one goes in its own tab. Open them with `Ctrl+O`, the **+** button or by dragging them into the window. Switch tabs with `Ctrl+Tab`.

## Do my documents leave my device?

No, unless you decide so. Opening, annotating, merging, OCR and redaction work on your device. The only thing that sends data is the **AI Assistant** if you choose Gemini or OpenAI (see [AI Assistant](ayuda:asistente)).

## Does OCR work without internet?

Yes. Only the first time it may need internet, if the installer didn't include its models: they're downloaded once and stay on the device.

## I use the application in the browser. What does it download?

What it needs to work, only once: the base when you open it, the viewer engine when you open your first document and the OCR models the first time you use them. It stays stored in that browser. In **Settings → Downloaded resources** you can see how much each part takes up, download it in advance or delete it. Your documents are not uploaded anywhere.

## I can't select the text of a PDF

It's probably a scan or a photo: it has no text, only an image. Use **OCR** in the side panel to read it (see [Search, OCR and redaction](ayuda:buscar)).

## A scanned page is sideways or upside down

**Rotate → Fix scan orientation** straightens it by itself. For all pages, **Fix orientation (all pages)**.

## Can I recover what I redacted?

No, and that's the point: redaction deletes the text and images it covers. That's why the redacted document is saved as a copy and the original stays intact.

## Is my signature legally valid?

It's a **visual** signature (a stroke or an image), like signing a scanned paper by hand. It doesn't carry a digital certificate.

## How do I undo a change?

`Ctrl+Z` undoes and `Ctrl+Y` redoes: annotations, stamps, signatures, what you fill in on a form and page changes, as long as the document is still open.

## I closed without saving. Did I lose my changes?

If you close a tab with changes, the application asks you first whether you want to save them. If you chose **Close without saving**, those changes can't be recovered.

## Emoji disappear when saving or when opening the PDF in another program

The font the PDF uses for free text doesn't have emoji: depending on the reader, they show or not. To make sure they always show, use normal letters and symbols, or insert an image.

## How do I change the language?

In **Settings → Appearance → Language**: Spanish or English. The language changes the next time you open the application. The installer asks for it too.

## The application doesn't do something I expected

Go to **Settings → View Diagnostic Log**: it has what the application did and the errors. It'll help if you need to ask for help.
