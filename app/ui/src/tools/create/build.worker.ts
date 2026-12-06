// «Crear PDF»: hace el PDF con pdfmake en un worker, para que escribir en el editor no se trabe con
// un documento largo (y para poder pararlo si tarda demasiado: builder.ts). Recibe el código y
// devuelve el PDF o el problema (definition.ts).
//
// pdfmake no descarga nada: las imágenes van dentro del código y las fuentes, dentro de la app
// (Roboto, la de pdfmake, y las tres estándar del PDF: Helvetica, Times y Courier).
import pdfMake from 'pdfmake/build/pdfmake';
import roboto from 'pdfmake/build/vfs_fonts';
import courier from 'pdfmake/build/standard-fonts/Courier';
import helvetica from 'pdfmake/build/standard-fonts/Helvetica';
import times from 'pdfmake/build/standard-fonts/Times';
import { parseDefinition, titleOf } from './definition.ts';
import type { BuildReply, BuildRequest } from './protocol.ts';

pdfMake.addVirtualFileSystem(roboto);
for (const fonts of [helvetica, times, courier]) pdfMake.addFontContainer(fonts);
pdfMake.setUrlAccessPolicy(() => false);

const scope = self as unknown as {
  onmessage: ((ev: MessageEvent<BuildRequest>) => void) | null;
  postMessage(message: BuildReply, transfer?: Transferable[]): void;
};

scope.onmessage = async ({ data }: MessageEvent<BuildRequest>) => {
  const reply = await build(data);
  if (reply.ok) scope.postMessage(reply, [reply.pdf]);
  else scope.postMessage(reply);
};

async function build({ id, code }: BuildRequest): Promise<BuildReply> {
  const parsed = parseDefinition(code);
  if ('problem' in parsed) return { id, ok: false, problem: parsed.problem };
  try {
    // pdfmake añade cosas a la definición: le llega una copia (el original no se vuelve a usar).
    const buffer: Uint8Array = await pdfMake.createPdf(parsed.definition as never).getBuffer();
    const pdf = buffer.slice().buffer as ArrayBuffer;
    return { id, ok: true, pdf, title: titleOf(parsed.definition) };
  } catch (err) {
    const detail = err instanceof Error ? err.message : String(err);
    return { id, ok: false, problem: { kind: 'pdf', detail } };
  }
}
