// Motor de EmbedPDF para las pruebas de Python (tests/pdfkit.py): hace una tarea sobre un PDF con
// el mismo código y el mismo PDFium que la ventana.
//
//   node engine_task.mjs <tarea> <args JSON> <entrada.pdf> <salida.pdf>
//
// Además de las de engine-tasks.ts tiene las que en la app hace el visor: poner marcas de censura
// (como redaction.ts) y aplicarlas (como redact/apply.ts), escribir metadatos, cambiar las páginas (como document/pages.ts), sacar
// copias (document/copy.ts), lo que necesita el OCR (ocr/recognize.ts) y el texto que recibe Python, con el mismo motor:
// lib/pdf-engine/native.ts. Las que no devuelven un PDF escriben un JSON.
import fs from 'node:fs';
import { createRequire } from 'node:module';
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const ui = path.join(root, 'app', 'ui');
const modules = path.join(ui, 'node_modules', '@embedpdf');
const url = (file) => pathToFileURL(file).href;

const { init } = await import(url(path.join(modules, 'pdfium', 'dist', 'index.js')));
const { AppNative } = await import(url(path.join(ui, 'src', 'lib', 'pdf-engine', 'native.ts')));
const { PdfAnnotationSubtype, PdfStandardFont, PdfTextAlignment, PdfVerticalAlignment } = await import(url(path.join(modules, 'models', 'dist', 'index.js')));
const { standardFontText } = await import(url(path.join(ui, 'src', 'lib', 'standard-font.ts')));
const { runTask } = await import(url(path.join(ui, 'src', 'lib', 'engine-tasks.ts')));
const { imagesPdf } = await import(url(path.join(ui, 'src', 'lib', 'images', 'images.ts')));

const [task, rawArgs, input, output] = process.argv.slice(2);
const args = JSON.parse(rawArgs);
const wasm = fs.readFileSync(path.join(modules, 'pdfium', 'dist', 'pdfium.wasm'));
const pdfium = await init({ wasmBinary: wasm.buffer.slice(wasm.byteOffset, wasm.byteOffset + wasm.byteLength) });
pdfium.PDFiumExt_Init();
const engine = new AppNative(pdfium);

const file = fs.readFileSync(input);
const buffer = file.buffer.slice(file.byteOffset, file.byteOffset + file.byteLength);

/** Abre el PDF como el visor, hace `use(doc)` y lo cierra; devuelve lo que devuelve `use`. */
async function opened(use) {
  const doc = await engine.openDocumentBuffer({ id: 'test', content: buffer }, { password: args.password ?? undefined, normalizeRotation: true }).toPromise();
  try {
    return await use(doc);
  } finally {
    await engine.closeDocument(doc).toPromise();
  }
}

/** Las tareas que aquí hace el visor: abrir, cambiar y guardar. */
const edit = (change) => opened(async (doc) => {
  await change(doc);
  return engine.saveAsCopy(doc).toPromise();
});

const json = (value) => new TextEncoder().encode(JSON.stringify(value));

function mark(doc, { page, rect: [x0, y0, x1, y1], color }, index) {
  const box = { origin: { x: x0, y: y0 }, size: { width: x1 - x0, height: y1 - y0 } };
  return engine.createPageAnnotation(doc, doc.pages[page], {
    type: PdfAnnotationSubtype.REDACT, id: `marca-${index}`, pageIndex: page, rect: box, segmentRects: [box],
    color, overlayColor: color, strokeColor: '#E53935', opacity: 1, flags: ['print'],
  }).toPromise();
}

let result;
if (task === 'mark') {
  result = await edit(async (doc) => {
    for (const [index, item] of args.marks.entries()) await mark(doc, item, index);
  });
} else if (task === 'redact') {
  // Aplica las marcas de censura, como el visor en su documento (redact/apply.ts).
  result = await edit(async (doc) => {
    for (const page of doc.pages) await engine.applyAllRedactions(doc, page).toPromise();
  });
} else if (task === 'freetext') {
  // Textos libres en la página 1 como los crea el visor (annotations.ts), uno debajo de otro:
  // args.texts; con args.clean, antes se quita lo que la fuente no tiene (lib/standard-font.ts).
  result = await edit(async (doc) => {
    for (const [i, raw] of args.texts.entries()) {
      const box = { origin: { x: 40, y: 40 + i * 60 }, size: { width: 400, height: 40 } };
      await engine.createPageAnnotation(doc, doc.pages[0], {
        type: PdfAnnotationSubtype.FREETEXT, id: `texto-${i}`, pageIndex: 0, rect: box,
        contents: args.clean ? standardFontText(raw).text : raw, fontSize: 20, fontColor: '#000000',
        fontFamily: PdfStandardFont.Helvetica, opacity: 1, textAlign: PdfTextAlignment.Left,
        verticalAlign: PdfVerticalAlignment.Top, color: '#FFFFFF', backgroundColor: '#FFFFFF',
      }).toPromise();
    }
  });
} else if (task === 'meta') {
  result = await edit((doc) => engine.setMetadata(doc, args.metadata).toPromise());
} else if (task === 'pages') {
  // args.ops: [operación, ...argumentos] en orden; 'remove-restore' borra una página y la
  // devuelve desde su copia guardada (deshacer un borrado).
  result = await edit((doc) => {
    for (const [op, ...rest] of args.ops) {
      if (op === 'rotate') engine.rotatePages(doc, ...rest);
      else if (op === 'move') engine.movePage(doc, ...rest);
      else if (op === 'remove') engine.removePage(doc, ...rest);
      else if (op === 'blank') engine.insertBlankPage(doc, ...rest);
      else if (op === 'duplicate') engine.duplicatePage(doc, ...rest);
      else if (op === 'insert-pdf' || op === 'replace-pdf') {
        // Las páginas del PDF de unas imágenes (args: posición y archivo), como pages.ts insertPdf
        // (detrás de la página) y replaceWithPdf (en su lugar).
        const [at, file] = rest;
        const bytes = fs.readFileSync(file);
        const { stash } = engine.stashPdf(bytes.buffer.slice(bytes.byteOffset, bytes.byteOffset + bytes.byteLength));
        if (op === 'replace-pdf') engine.removePage(doc, at);
        engine.restorePages(doc, stash, op === 'replace-pdf' ? at : at + 1);
        engine.dropStash(stash);
      } else if (op === 'remove-restore') {
        const stash = engine.stashPage(doc, rest[0]);
        engine.removePage(doc, rest[0]);
        engine.restorePages(doc, stash, rest[0]);
        engine.dropStash(stash);
      } else throw new Error(`Operación desconocida: ${op}`);
    }
  });
} else if (task === 'images') {
  // El PDF de unas imágenes JPG (lib/images/images.ts): args.images, [{ file, width, height,
  // rotation, options }] con el tamaño tal como se ve. El archivo de entrada no se usa.
  const pages = args.images.map(({ file, width, height, rotation, options }) => ({
    image: { name: path.basename(file), blob: new Blob([fs.readFileSync(file)], { type: 'image/jpeg' }), url: '', width, height },
    rotation,
    options,
  }));
  result = new Uint8Array(await imagesPdf(pages));
} else if (task === 'copy' || task === 'extract') {
  // Las copias que saca el visor (como document/copy.ts): args.withoutText, args.decrypt y,
  // para extraer, args.indices.
  result = await opened((doc) => task === 'copy'
    ? engine.saveCopy(doc, { withoutText: args.withoutText, decrypt: args.decrypt, password: args.password })
    : engine.extractCopy(doc, args.indices, args.withoutText));
} else if (task === 'facts') {
  result = await opened((doc) => json(engine.documentFacts(doc)));
} else if (task === 'ocr-write') {
  // Las palabras del OCR como texto invisible (como canvas.writeOcrText): args.pages.
  result = await edit((doc) => engine.writeOcrText(doc, args.pages));
} else if (task === 'ocr-facts') {
  result = await opened((doc) => json(engine.pageFacts(doc, args.index)));
} else if (task === 'ocr-image') {
  // Una imagen para el OCR: {width, height, data} con los píxeles RGB en base64.
  result = await opened((doc) => {
    const { width, height, data } = engine.pageImage(doc, args.index, args.scale, args.clip);
    return json({ width, height, data: Buffer.from(data).toString('base64') });
  });
} else if (task === 'texts') {
  // El texto de unas páginas para Python (page-text.ts): {pages, data} con los datos en base64.
  result = await opened((doc) => {
    const { pages, data } = engine.pageTexts(doc, args.indices);
    return json({ pages, data: Buffer.from(data).toString('base64') });
  });
} else if (task === 'renew') {
  // Los documentos abiertos pasan a otro motor, como al renovarlo (lib/pdf-engine/index.ts).
  result = await opened(async (doc) => {
    engine.removePage(doc, 0);
    await engine.createDocument('vacio').toPromise();
    const module = await init({ wasmBinary: wasm.buffer.slice(wasm.byteOffset, wasm.byteOffset + wasm.byteLength) });
    const next = new AppNative(module);
    const docs = [];
    for (const packed of engine.packDocuments()) docs.push(await next.unpackDocument(packed).toPromise());
    const { documents, stashes } = next.memoryState();
    const added = await next.importPages(docs[1], docs[0], [0]).toPromise();
    return json({ documents, stashes, pages: docs.map((d) => d.pageCount), added: added.length });
  });
} else {
  result = await runTask(engine, task, buffer, args);
}
fs.writeFileSync(output, Buffer.from(result));
