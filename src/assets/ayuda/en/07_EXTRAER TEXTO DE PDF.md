# :search: Extract text from PDF

Search many PDFs at once for the pages that mention something and put them together in a new PDF.

## What it's for

Imagine a folder with 200 scanned invoices where you only need the pages that mention “travel expenses”. **Extract** finds them in all the files (scanned ones too, with OCR) and saves those pages in a new PDF, without opening the documents one by one.

![The Extract tool with its numbered parts](/ayuda_img/extraer.png)

| | Part | What it's for |
|---|---|---|
| **1** | **Mode** | **Smart search** (by words) or **By page range** (the same pages from each file). |
| **2** | **Reference document** | Optional: an example PDF of what you're looking for. |
| **3** | **Search pattern** | The words you're looking for and how to compare them. |
| **4** | **Target documents and destination** | The PDFs to search and where to save the result. |
| **5** | **Start Search and Extraction** | Starts; **Cancel** stops it. |
| **6** | **Log and matches table** | What's happening and what it found. |

## Step 1: Reference document (optional)

If you have an example of the page you're looking for (a sample invoice, a certificate), open it with **Open Reference PDF**. Its words help score the pages that look like it higher.

* In **Reference pages** say which pages of the example to use, for example `1,3-5`. Empty = all.
* **Remove** stops using it.

## Step 2: Search pattern

* **Keywords:** type the terms, one per line or separated by commas (`travel expenses, per diem`).
* **Presets** (the lightning bolt) fills in typical words: invoices, identification, contracts, balance sheets, certificates.
* **All words (AND):** the page must contain all of them. **Any word (OR):** one is enough.
* **Ignore accents** (á = a), **Match case** and **Whole words** adjust the comparison.
* **Suggested pages in targets:** if you know what you're looking for is usually on certain pages (`1,2`), type them. Empty = all.

## Step 3: Target documents and destination

* **Load PDFs…** or **Add Folder…** to choose where to search. **Clear** empties the list.
* **Destination:** the folder where the result is saved (**Change Folder…**, **Open Folder**).
* **Combine into one PDF** puts all the pages found together; **One file per PDF** creates one file for each document with matches.

Click **Start Search and Extraction**. If a PDF has a password, you'll be asked for it.

## Results

* The **Operation log** tells, file by file, which pages match, whether any needed OCR and where the result was saved.
* The **Matches table** lists each page found: document, page, score, matching terms and mode (text or OCR).
* **View Generated PDF** opens the result in the viewer.

> **Tip:** Scanned PDFs take longer, because each page goes through OCR. If you know which pages usually have what you're looking for, enter them in **Suggested pages** to go faster.

## By page range

To take **the same pages** out of many files without searching text (for example, the first page of each contract): choose the **By page range** tab, type the pages (`1-3, 5, 8-10`), load the target documents and click **Start**.
