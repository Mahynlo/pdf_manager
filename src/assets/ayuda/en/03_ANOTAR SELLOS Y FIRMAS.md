# :pen-line: Annotations, stamps and signatures

Highlight, write, draw, add stamps and sign on the PDF.

## The annotation toolbar

Click **Annotate** on the viewer toolbar to open it; click it again to close it. Choose a tool and use it on the page: it stays active until you choose another one. When you close the toolbar you go back to text selection.

![The annotation toolbar with its numbered groups](/ayuda_img/barra-anotaciones.png)

| | Group | Tools |
|---|---|---|
| **1** | **Mark up text** | Highlight, Underline, Strike out, Squiggly underline, **Mark missing text** (marks where text is missing and you type what's missing) and **Replace text** (strikes out what's extra and you type the new text). Drag over the text. |
| **2** | **Shapes** | Rectangle, circle or ellipse, line, arrow, **polyline** and **polygon** (click each vertex; double-click to finish). |
| **3** | **Freehand** | Pen, **marker** (translucent stroke, like a highlighter pen) and fine drawing. |
| **4** | **Insert** | **Text** (`T`): click where you want to write. Right-click the button to choose **Text with arrow** (callout) or **Sticky note**. **Image**: choose a file and click where to place it. |
| **5** | **Style** | That of the chosen tool: quick colors and, depending on the tool, **color**, **thickness**, **fill** and **font size**. Each tool remembers its own, even after closing the app. |

> **Tip:** To highlight quickly you don't need to open the toolbar: select the text with the selection tool and choose **Highlight** in the bar that appears.

If the window is narrow, each group is put into one button: it shows the last tool you used and its arrow opens the others.

## Editing an annotation

Choose the **Pointer** (on the viewer toolbar) and click the annotation:

* **Drag it** to move it, or use the arrow keys.
* Pull its **corners** to resize it.
* In the bar that appears you change its **color**, the stroke **thickness**, the **fill** of shapes and the **font size** (only what that annotation has), and you have **Edit text**, **Bring to front**, **Send to back** and **Delete** (`Del`).
* **Shapes** and **strokes** also have **Duplicate** (`Ctrl+D`) and **Create stamp**, which saves the selection in **Custom** in the stamps panel so you can place it on any PDF.

Everything can be undone with `Ctrl+Z`.

## Color, thickness and fill

The style buttons open a small panel, on the annotation toolbar and on the bar of a selected annotation:

* **Color:** click one in the palette and it's applied. In **Custom** you choose any color: with the color square and bar, by typing its code (`#1565C0`) or with the eyedropper, which picks a color from the screen. It's applied when you click **Apply**, and saved in **Recent**.
* **Thickness:** from 0.5 to 100 points. Move the slider, click a quick value or type the exact number and press `Enter`. The preview shows how it looks. The panel stays open so you can fine-tune; close it with `Esc` or by clicking outside.
* **Fill** (rectangle, ellipse, polygon and text): a color or **No fill**.
* **Font size** (text): from 6 to 96 points, like the thickness.

## Text on the page

* The **free text** box grows as you type so everything is visible.
* It supports accented letters, ñ, numbers and the usual symbols (€, quotes, dashes…).

> **Note:** Emoji can be typed, but they're saved as text: depending on the PDF reader used to open the file, they may or may not show.

## Stamps

Open the **Stamps and signatures** panel (the stamp icon in the side panel). Choose a stamp and click on the page to place it; `Esc` cancels.

![The stamps panel](/ayuda_img/panel-sellos.png)

* **Standard:** Approved, Draft, Confidential, Final, Completed, Void, the Witness, Initial and Sign Here arrows, the ✔ and ✘ marks…
* **Text:** your legends, like “PAID” or “REVIEWED”. Create them with **Text stamp…**: type the text, choose the size and color and click **Save New**. Also from **⋮ → Manage Legends and Stamps**.
* **Custom:**
    * **From image…:** a logo or a scanned signature (PNG, JPG or SVG).
    * **From selection:** turns the annotations you selected with the Pointer into a stamp (they must be on the same page). Useful for repeating a set of text and shapes.

A placed stamp is moved, resized and deleted like any annotation. Text stamps become **free text**: they can be edited.

> **Note:** Legends only support letters, numbers and the usual symbols: emoji and symbols like ✓ can't be used because the PDF font doesn't have them.

## Signatures

In the same panel, **Signatures** tab → **New signature…**:

1. Choose how to make it: **Draw** (with the mouse, your finger or a pen), **Type** your name in a handwritten font, or upload an **Image**.
2. If you want, add your **initials**.
3. Choose the ink color.
4. Check **Save on this device to reuse it** if you'll use it again; otherwise it's deleted when the application closes.
5. Click **Create signature**, then click the signature (or the initials) and click on the page.

> **Important:** It's a **visual** signature (a stroke or an image), without a digital certificate. It doesn't replace a legally valid electronic signature.

## Saving annotations

Annotations, stamps and signatures are saved **inside the PDF** when you press `Ctrl+S` or **Save PDF as…**. They're standard annotations: they show in any PDF reader, and many readers let you keep editing them.
