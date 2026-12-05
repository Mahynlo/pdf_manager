# :text-cursor-input: Forms

Fill in a PDF's fields, create your own fields and save or load their data.

## The forms toolbar

Click **Forms** on the viewer toolbar to open it; click it again to close it. It's separate from **Annotate**: opening one closes the other. On a phone, **Forms** is in the bottom bar.

| Part | What it's for |
|---|---|
| **Fill in / Edit fields** | The mode. **Fill in** to type in the fields; **Edit fields** to select and move them and change their properties. |
| **Create field** | Text field, Checkbox, Radio button, Drop-down list and List box. |
| **Create several in a row** | The tool stays active after creating a field. |
| **Previous field / Next field** | Move from one field to the next while you fill in. |
| **Forms panel** | Opens the side panel with the list of fields, their properties and the data. |

## Filling in a form

1. Open the PDF and click **Forms**. If it was in **Edit fields**, click **Fill in**.
2. Click a field and type, check the box or choose an option from the list.
3. With **Next field** you go to the next one without looking for it on the page.
4. Save with `Ctrl+S`.

The **Forms panel** shows all the document's fields with their value, the page they're on and whether they're **Required** or **Read-only**. At the top it says how many have a value (“3 of 8 filled in”). Click a field in the list to go to it, ready to type. If there are many, type part of the name in the filter.

Every change can be undone with `Ctrl+Z`.

> **Note:** Fields without a border (common in forms drawn on the page) are filled in the same way, but in **Edit fields** they can be hard to see: look for them in the panel's list.

## Creating fields

1. On the toolbar (or in the panel) choose a **Create field** tool.
2. Click on the page, or drag to give it the size you want (except checkboxes and radio buttons).
3. The field is created with a name like “Text 1”, “Checkbox 1” or “Option 1”, and the mode switches to **Edit fields** with it selected and its properties in the panel.

To place several fields of the same type, turn on **Create several in a row**: the tool stays active until you press `Esc` or **Edit fields**.

In **Edit fields** a field is moved, resized and deleted (`Del`) like an annotation. In the bar that appears when you select it, **Field properties** (or double-click) opens its properties in the panel.

## Field properties

Each change is applied right away. Depending on the field type, the panel shows these sections:

**Field** (all):

* **Name:** identifies the field and is the name used when exporting the data. It has no accents (they're removed automatically). It changes when you press `Enter` or leave the box.
* **Required:** it must be filled in before submitting the form.
* **Read-only:** visible but can't be changed when filling in.
* **Don't export:** not included when exporting the data.

**Text** (text fields):

* **Maximum length:** how many characters it accepts. Empty means **No limit**.
* **Multiline:** allows several lines.
* **Password:** what's typed shows as dots.
* **One character per box:** splits the width into as many boxes as the maximum length, like paper forms. It needs a maximum length.

**Options** (drop-down lists and list boxes):

* One row per option: type in it to change it and click **×** to remove it. **Add option** puts another one at the end.
* **Multiple selection** (list box): several can be chosen.
* **Allow typing** (drop-down list): besides choosing, another value can be typed.

**Buttons** (radio buttons):

* **Buttons with the same value turn on together.**
* **Keep one selected:** always on; it can't be turned off.
* The list of the group's buttons: click one to go to it, or **×** to remove it.
* **Add button:** another button in the same group, next to the last one.
* **Duplicate group:** copies the buttons below, as a new group.

**Style:** border color, fill, border thickness and font size, with the same buttons as annotations.

At the end is **Delete field**.

> **Tip:** Fields with the same name are the same field and share the value. If you give a field the name of another one of the same type, the application asks whether you want to **Join** them. That's how radio buttons are grouped: only one in a group can be selected.

> **Note:** Everything can be undone with `Ctrl+Z`, except renaming and the properties of action buttons and of signature fields that came with the PDF.

## Saving and loading the data

In the **Forms panel**, under **Form data**:

* **Export data…:** saves the field values to a `.json` file (without those marked **Don't export**). Useful as a backup or to fill in another PDF with the same fields.
* **Import data…:** fills in the fields with the values from a previously exported `.json`. It warns you if some value doesn't match any field.
* **Clear form:** clears the text, checkboxes and radio buttons. Lists keep the chosen option. It can be undone with `Ctrl+Z`.

## Saving the form

The values and the fields you created are saved **inside the PDF** with `Ctrl+S` or **Save PDF as…**. They're standard fields: they can be filled in with any PDF reader.

> **Important:** Action buttons and digital signature fields can't be created, and any JavaScript the form contains isn't run.
