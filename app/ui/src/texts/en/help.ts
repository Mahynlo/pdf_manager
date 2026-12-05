// Help texts (tools/help). The guides aren't here: they're Markdown in src/assets/ayuda/en/.
import type { Texts } from '../index.ts';

export default {
  title: 'Help and User Guide',
  subtitle: 'How to use each tool in Extraer PDFs',
  search: 'Search help…',
  searchLabel: 'Search help',
  clearSearch: 'Clear search',
  noResults: (query: string) => `Nothing about “${query}”. Try another word.`,
  results: (n: number) => (n === 1 ? '1 result' : `${n} results`),
  guides: 'Guides',
  onThisPage: 'In this guide',
  showGuides: 'Show guides',
  previous: 'Previous',
  next: 'Next',
  empty: 'There are no help guides.',
  loading: 'Loading…',
  zoomImage: 'View larger image',
  closeImage: 'Close image',
  shortcuts: {
    title: 'Keyboard shortcuts',
    icon: 'keyboard',
    summary: 'Key combinations for the viewer and the window. They’re also in Settings.',
    or: 'or',
  },
} satisfies Texts['help'];
