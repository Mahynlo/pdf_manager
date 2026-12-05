// Extract texts (tools/extract). The operation log is written by the backend.
import type { Texts } from '../index.ts';

export default {
  title: 'Smart PDF Extraction',
  subtitle: 'Keyword scanning, multi-layer OCR and contextual document similarity',
  tabs: {
    smart: 'Smart search',
    range: 'By page range',
  },
  reference: {
    title: 'Step 1: Reference Document (Optional)',
    open: 'Open Reference PDF',
    remove: 'Remove',
    file: (name: string | null) => `Reference: ${name ?? 'no file'}`,
    kind: (kind: string | null) => `Type: ${kind ?? '-'}`,
    pages: 'Reference pages (e.g. 1,3-5) — Empty = all',
  },
  criteria: {
    title: 'Step 2: Search Pattern and Criteria',
    presets: 'Presets',
    keywords: 'Keywords / titles / names (one per line or comma-separated)...',
    matchAll: 'All words (AND)',
    matchAny: 'Any word (OR)',
    ignoreAccents: 'Ignore accents (á=a)',
    caseSensitive: 'Match case',
    wholeWord: 'Whole words',
    hints: 'Suggested pages in targets (e.g. 1,2) — Empty = all',
  },
  range: {
    title: 'Direct Extraction by Page Range',
    text: 'Quickly extracts specific pages from the selected target documents, without analyzing their text:',
    placeholder: 'Example: 1-3, 5, 8-10, 15',
  },
  targets: {
    title: 'Step 3: Target Documents and Destination',
    count: (n: number) => `Files: ${n}`,
    load: 'Load PDFs...',
    addFolder: 'Add Folder...',
    clear: 'Clear',
    listTip: 'Documents to scan',
    destination: (name: string) => `Destination: ${name}`,
    changeFolder: 'Change Folder...',
    openFolder: 'Open Folder',
    single: 'Combine into one PDF',
    split: 'One file per PDF',
  },
  run: {
    start: 'Start Search and Extraction',
    cancel: 'Cancel',
    cancelling: 'Cancelling...',
    open: 'View Generated PDF',
    idle: 'No search run yet',
    starting: 'Starting analysis…',
    finished: (count: number, files: number, name: string) =>
      `Finished: ${count} match(es) in ${files} file(s). Output: ${name}`,
    startError: (message: string) => `✗ ${message}`,
    error: (message: string) => `❌ Error: ${message}`,
    closeTitle: 'Extraction in progress',
    closeQuestion: 'An extraction is in progress. Cancel it and close the tab?',
  },
  results: {
    log: 'Operation log',
    table: (n: number) => `Matches (${n})`,
    columns: ['Document', 'Page', 'Score', 'Matching Terms', 'Mode'],
  },
} satisfies Texts['extract'];
