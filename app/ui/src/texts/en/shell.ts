// Main window texts (App.svelte, shell/): header, tabs, Home and startup.
import type { Texts } from '../index.ts';

export default {
  boot: {
    waiting: 'Waiting for the Python backend… This interface opens from the app: '
      + 'run “uv run python -m app.main --dev” from the project root.',
    steps: ['Preparing the environment…', 'Loading the PDF engine…', 'Opening the application…'],
    privacy: 'Your PDFs are processed on this device: they aren’t uploaded to any server.',
    notIsolated: 'This page needs the COOP and COEP headers to use shared memory.',
    failed: (message: string) => `Error starting the interface: ${message}`,
  },
  header: {
    appName: 'Extraer PDFs',
    brandMenu: 'Application menu',
    tabs: 'Open tabs',
    closeTab: { label: 'Close tab', shortcut: 'Ctrl+F4' },
    openPdf: { label: 'Open PDF or images', shortcut: 'Ctrl+O' },
    tabsList: 'List of open tabs',
    scrollTabsStart: 'Show previous tabs',
    scrollTabsEnd: 'Show next tabs',
    theme: 'Switch light / dark theme',
  },
  brand: {
    openPdf: 'Open PDF or images (Ctrl+O)',
    imagesToPdf: 'Images to PDF…',
    theme: 'Toggle light / dark theme',
  },
  tab: {
    close: 'Close tab',
    closeOthers: 'Close other tabs',
    closeRight: 'Close tabs to the right',
    moveLeft: 'Move left (Ctrl+Shift+PgUp)',
    moveRight: 'Move right (Ctrl+Shift+PgDn)',
    copyPath: 'Copy file path',
    pathCopied: 'Path copied to the clipboard',
    reveal: 'Open folder in Explorer',
  },
  status: { idle: 'Ready • Extraer PDFs' },
  ocrDownload: {
    start: (megabytes: number) => `Downloading the OCR models (${megabytes} MB). This is only needed the first time.`,
    progress: (percent: number) => `Downloading OCR models… ${percent}%`,
    done: 'OCR models downloaded',
    failed: 'the models could not be downloaded. Check your internet connection and try again.',
  },
  opened: (name: string) => `Opened: ${name}`,
  reopen: (name: string) => `${name} is no longer open: open it again to view it.`,
  openFailed: (tool: string, message: string) => `Couldn't open ${tool}: ${message}`,
  quit: {
    unsavedTitle: 'Unsaved files',
    jobsTitle: 'Work in progress',
    unsaved: (list: string) => `These documents have unsaved changes:\n\n${list}`,
    jobs: (list: string) => `The work in progress will be cancelled:\n\n${list}`,
    question: 'Close the application anyway?',
  },
  beta: {
    label: 'Beta',
    tip: 'In testing: not fully tested yet and it may have bugs. Save your work often.',
  },
  home: {
    title: 'Home',
    local: 'Everything is processed on your device',
    localTip: 'Your documents aren’t uploaded to any server',
    heading: 'What would you like to do today?',
    lead: 'Open a document or choose a tool to get started.',
    open: {
      title: 'Open a document',
      text: 'Drag a PDF or images here, or click',
      touch: 'Choose a PDF or images to view and edit them.',
      button: 'Open file',
      formats: ['PDF', 'PNG', 'JPG', 'WEBP'],
    },
    tools: 'Tools',
  },
  recent: {
    title: 'Recent files',
    clear: 'Clear',
    empty: 'No recent files',
    remove: 'Remove from recent',
    menu: {
      open: 'Open document',
      reveal: 'Open location in Explorer',
      copyPath: 'Copy file path',
      remove: 'Remove from list',
    },
  },
  tools: {
    extract: {
      title: 'Extract',
      menuLabel: 'Extract text',
      card: { title: 'Extract text from PDF', text: 'Search many PDFs at once for the pages that mention something and put them together.' },
    },
    merge: {
      title: 'Merge',
      menuLabel: 'Merge PDFs',
      card: { title: 'Merge PDFs', text: 'Join several PDFs into one, choosing which pages go in and in what order.' },
    },
    security: {
      title: 'Security',
      menuLabel: 'Security',
      card: { title: 'Security Management', text: 'Protect a PDF with a password and permissions, or remove its protection.' },
    },
    create: {
      title: 'Create PDF',
      menuLabel: 'Create PDF with code',
      card: { title: 'Create PDF with code', text: 'Write a document with pdfmake and watch it as you type.' },
    },
    settings: { title: 'Settings', menuLabel: 'Settings' },
    help: { title: 'Help', menuLabel: 'Help' },
  },
  actions: {
    openPdf: { title: 'PDF OCR', text: 'Open a scan and recognize its text so you can search and copy it.' },
    imagesToPdf: { title: 'Images to PDF', text: 'Turn photos and scans into a PDF document.' },
  },
} satisfies Texts['shell'];
