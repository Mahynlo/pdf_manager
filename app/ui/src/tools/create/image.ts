// «Crear PDF»: una imagen elegida por el usuario, como el trozo de código que la incrusta. pdfmake
// solo lee PNG y JPEG: las demás se convierten. Las grandes se reducen (el código lleva la imagen
// entera, en base64).
import { toJson5 } from './source.ts';

const MAX_SIDE = 2000; // píxeles
const MAX_WIDTH = 480; // puntos: el ancho que se le da en la página (cabe en un A4 con márgenes)
const KEEP = new Set(['image/png', 'image/jpeg']);

export type ImageData = { image: string; width: number } | { svg: string; width: number };

/** La imagen como la quiere pdfmake: `{ image: 'data:…', width }`, o `{ svg: '…', width }`. */
export async function imageData(blob: Blob): Promise<ImageData> {
  if (blob.type === 'image/svg+xml') return { svg: await blob.text(), width: MAX_WIDTH / 2 };
  const bitmap = await createImageBitmap(blob);
  try {
    const scale = Math.min(1, MAX_SIDE / Math.max(bitmap.width, bitmap.height));
    const width = Math.round(bitmap.width * scale);
    const height = Math.round(bitmap.height * scale);
    let data: Blob = blob;
    if (scale < 1 || !KEEP.has(blob.type)) {
      const canvas = new OffscreenCanvas(width, height);
      canvas.getContext('2d')!.drawImage(bitmap, 0, 0, width, height);
      // Con transparencia posible (PNG, GIF, WEBP), PNG; si no, JPEG, que ocupa mucho menos.
      const png = blob.type !== 'image/jpeg' && blob.type !== 'image/bmp';
      data = await canvas.convertToBlob(png ? { type: 'image/png' } : { type: 'image/jpeg', quality: 0.9 });
    }
    const points = Math.min(MAX_WIDTH, Math.round(bitmap.width * 0.75)); // 96 ppp → puntos
    return { image: await dataUrl(data), width: points };
  } finally {
    bitmap.close();
  }
}

/** El código de `blob` (`{ image: 'data:…', width: … }` en una línea, o del SVG). */
export async function imageCode(blob: Blob): Promise<string> {
  const data = await imageData(blob);
  return 'svg' in data ? toJson5(data) : `{ image: '${data.image}', width: ${data.width} }`;
}

function dataUrl(blob: Blob): Promise<string> {
  return new Promise((resolve, reject) => {
    const reader = new FileReader();
    reader.onload = () => resolve(reader.result as string);
    reader.onerror = () => reject(reader.error);
    reader.readAsDataURL(blob);
  });
}
