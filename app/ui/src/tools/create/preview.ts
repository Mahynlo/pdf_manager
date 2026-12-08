// «Crear PDF»: dibuja las páginas del PDF para la vista previa con el motor PDFium de la app (el
// mismo del visor), como imágenes. Solo las primeras: es una vista previa.
import { engine } from '$lib/engine.ts';
import type { PdfDocumentObject, PdfEngine } from '@embedpdf/models';

export const MAX_PAGES = 30;

export interface Rendered {
  pages: string[]; // URL blob: de cada página dibujada (hay que soltarlas: releasePages)
  total: number;
}

let serial = 0;

/**
 * Dibuja las páginas de `pdf` a `width` píxeles CSS de ancho. `stale()` dice si ya no hacen falta
 * (llegó otro PDF): entonces para y devuelve `null`.
 */
export async function renderPages(pdf: ArrayBuffer, width: number, stale: () => boolean): Promise<Rendered | null> {
  const pdfEngine = (await engine()) as unknown as PdfEngine<Blob>;
  const doc: PdfDocumentObject = await pdfEngine.openDocumentBuffer({ id: `create-preview-${++serial}`, content: pdf.slice(0) }).toPromise();
  const pages: string[] = [];
  try {
    for (const page of doc.pages.slice(0, MAX_PAGES)) {
      if (stale()) break;
      const scaleFactor = Math.min(3, Math.max(0.2, width / page.size.width));
      const blob = await pdfEngine.renderPage(doc, page, {
        scaleFactor, dpr: devicePixelRatio || 1, imageType: 'image/webp', withAnnotations: true, withForms: true,
      }).toPromise();
      pages.push(URL.createObjectURL(blob));
    }
  } finally {
    await pdfEngine.closeDocument(doc).toPromise();
  }
  if (stale()) {
    releasePages(pages);
    return null;
  }
  return { pages, total: doc.pageCount };
}

export function releasePages(pages: string[]): void {
  for (const url of pages) URL.revokeObjectURL(url);
}
