# :lock: Security

Protect a PDF with a password and permissions, or remove the protection from one of yours.

## Protecting a PDF

On the **Security Management** card, **Protect** tab:

![The Protect tab with its numbered parts](/ayuda_img/seguridad-proteger.png)

| | Part | What it's for |
|---|---|---|
| **1** | **Tabs** | **Unlock** or **Protect**. |
| **2** | **Select PDF to Protect** | The document you're adding the password to. |
| **3** | **Quick protection level** | Ready-made permissions. |
| **4** | **Custom permissions** | What can be done with the PDF, one by one. |
| **5** | **Passwords** | The user password and, optionally, the owner password. |
| **6** | **Encrypt and Save PDF** | Saves a protected copy. |

### Quick levels

* **No restrictions:** full access.
* **Read-only:** view, without editing or copying.
* **Print only:** print, without copying to another program.
* **Print and read:** read and print, without editing.
* **Very restrictive:** minimal access.

With **Advanced custom permissions** you check each one: print (normal or high quality), change the content, copy text and images, add comments, fill in forms and reorganize pages.

### The two passwords

* **User password (to open the PDF):** whoever has it can open and view it, with the permissions you chose.
* **Owner password (optional):** the “master key”. It lets you change the permissions or remove the protection.

The eye in each box shows what you typed, so you can check it.

### Which passwords are valid

So that any PDF reader can open the document, the new password only accepts **letters (with accents and ñ), numbers, spaces and keyboard symbols**. The application warns you in red if you type:

* emoji or special symbols;
* invisible characters (they sometimes slip in when pasting from another program);
* full-width letters or special spaces;
* more than 127 bytes (about 127 letters without accents).

> **Important:** If you forget the open password **there's no way to recover the document**. Keep it somewhere safe.

Click **Encrypt and Save PDF** and choose where to save the protected copy (AES-256 encryption). The original doesn't change.

## Unlocking a PDF

On the **Unlock** tab:

1. **Select Protected PDF.** The application shows whether it's protected, its encryption and the current permissions.
2. If it asks for a password, type it and click **Unlock and Open**.
3. **Save Without Password** creates a copy without a password or restrictions.

> **Note:** To remove the protection you need to know the password. The application doesn't crack other people's passwords.

## Opening a protected PDF

You don't need to unlock it to read it: open it in the viewer and the application will ask you for the password.
