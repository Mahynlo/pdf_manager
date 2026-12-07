// Common texts: buttons and dialogs in lib/ used by every tool.
import type { Texts } from '../index.ts';

export default {
  cancel: 'Cancel',
  accept: 'OK',
  yes: 'Yes',
  no: 'No',
  close: 'Close',
  fileTypes: {
    pdf: 'PDF files',
    txt: 'Text files',
    json: 'JSON data',
    json5: 'pdfmake code',
    images: 'Images',
    pdfAndImages: 'PDF and images',
  },
  uploadError: (status: number) => `Couldn't pass the file to Python (${status})`,
  password: {
    title: 'Protected PDF',
    needed: (name: string) => `“${name}” needs a password to open.`,
    placeholder: 'Password',
    unlock: 'Unlock',
    show: 'Show password',
    problems: {
      invisible: 'It has control or invisible characters. Type it again instead of pasting it.',
      symbols: 'No emoji or special symbols: other PDF readers couldn’t open it.',
      normalized: 'It has special spaces or full-width letters, which other readers read differently.',
      long: (bytes: number) => `Too long: at most ${bytes} bytes (about 100 characters).`,
    },
    hide: 'Hide password',
  },
} satisfies Texts['common'];
