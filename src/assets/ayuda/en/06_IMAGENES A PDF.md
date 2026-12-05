# :images: Images to PDF

Turn photos and scans into a PDF, add images as pages to an open PDF and save pages as images.

Formats that can be opened: **PNG, JPG, WebP, BMP, GIF and SVG**.


## Getting started

There are four ways to open images:

* **Home card:** click **Images to PDF** and choose one or more images.
* **Main menu:** **Images to PDF…**
* **Open** (`Ctrl+O`): the dialog accepts PDFs and images. If you choose several images, they're put together in one document.
* **Drag:** drop the images onto the window from File Explorer.

Images that can't be read are reported and skipped; the rest go ahead.


## The “Images to PDF” dialog

Each image becomes a page.

![The Images to PDF dialog with its numbered parts](/ayuda_img/imagenes-dialogo.png)

| | Part | What it's for |
|---|---|---|
| **1** | **Settings for all pages** | Paper size, orientation, margin and fit. |
| **2** | **The pages** | All of them as they'll look. Drag to change the order; **Add images…** adds more at the end. |
| **3** | **Large view** | The chosen page, with its sheet and margin. |
| **4** | **Settings for this page** | Its own orientation. |
| **5** | **Rotate, move up, move down and remove** | The chosen page. |

### Settings for all pages

* **Paper size:** A4, Letter, Oficio (21.6 × 34 cm), Legal, A5, A3 or **Same as the image** (the sheet takes the shape of the image, with the long side of an A4).
* **Orientation of all pages:**
    * **Automatic:** each page comes out portrait or landscape depending on the shape of its image. A tall photo stays portrait and a screenshot landscape, without doing anything.
    * **Portrait** or **Landscape:** all the same.
* **Margin:** no margin, small (5 mm), normal (10 mm) or wide (20 mm).
* **Fit:**
    * **Fit whole image:** the whole image is visible; there may be blank space at the sides.
    * **Fill (crops):** the image covers the whole sheet and whatever's extra is cropped.

With **Same as the image** orientation and fit aren't needed: the sheet already has the shape of the image.

The application remembers the last settings you used.

### Page preview

* The grid shows **each page as it'll look in the PDF**, with its sheet, margin and orientation.
* Click a page to see it large. Below it shows, for example, “Page 2 of 5 · A4 landscape · 29.7 × 21 cm”. In the large view the margin is marked with a dotted line.
* Move from one page to another with **‹ ›** or the arrow keys.
* **Drag** the pages in the grid to change the order.

### Settings for each page

Below the large view:

* **Orientation of this page:**
    * **Like all pages:** follows the general setting.
    * **Portrait** or **Landscape:** for this page only. Use it when the automatic orientation isn't what you want. The page shows a **blue pencil** in the grid and doesn't change even if you change the orientation of all pages.
* **Rotate** 90° clockwise (for photos taken sideways).
* **Move up** and **Move down** to reorder.
* **Remove** the page (also with `Del`).
* **Add images…** (above the grid) adds more images at the end.

Click **Create PDF**.

> **Tip:** JPG photos are saved as they are, without recompressing: they don't lose quality or take up more space. Phone photos come out straight (their orientation is respected). PNG images keep their transparency.


## The new document

The PDF opens in a viewer tab as a **new, unsaved document** (the tab shows a dot ●). You can use the whole viewer: annotate, add stamps and signatures, recognize the text with **OCR** (useful for photos of documents: the text can then be searched and copied), rotate or reorder pages.

To save it press `Ctrl+S`: as it doesn't have a file yet, **Save as** opens. From then on it's a normal PDF and appears in Recent files.


## From the viewer's “Pages” and “Export” buttons

On the viewer's top toolbar (on a phone, inside the **⋮** menu):

* **Pages → Insert pages from images…:** choose images and they're added as pages after the current page, with the same dialog. It can be undone (`Ctrl+Z`).
* **Pages → Adjust page image…:** rebuilds the current page with another paper size, orientation, margin, fit or rotation. It can be undone.
    * It's only available on pages created from images **while the document is still open**. When you close it and open it again, those pages become normal pages.
    * The annotations on that page are removed when you adjust it (`Ctrl+Z` brings them back).
* **Export → Export pages as images (PNG, JPG)…:** saves each page as an image, with its annotations, in the folder you choose.
    * **Format:** PNG (lossless) or JPG (smaller).
    * **Resolution:** 96 dpi (screen), 150 dpi (recommended) or 300 dpi (print).
    * **Pages:** all, the current one or a range like `1-3, 5`.
    * The files are named like the document with the page number: `report_p1.png`, `report_p2.png`… (with a leading zero, `report_p01.png`, if the document has 10 pages or more, so they sort correctly).
    * In the browser version, if the browser doesn't let you choose a folder, the images are downloaded.

> **Note:** Don't confuse it with **Extract all images from the document…**, which takes out the original images inside the PDF (photos, logos), without the annotations or the rest of the page.
