// La licencia de la app y las de terceros, en la raíz de la interfaz compilada (escritorio y
// navegador): tienen que acompañar a la app al distribuirla. Las de terceros se ven en Ajustes →
// Licencias de terceros. El archivo lo genera installer/licenses.py. Ver docs/web/licencias.md.
import type { Plugin } from 'vite';

const FILES = ['LICENSE', 'NOTICE', 'THIRD_PARTY_LICENSES.txt'];
const source = (name: string) => new URL(`../../${name}`, import.meta.url);

export function legalFiles(): Plugin {
  return {
    name: 'legal-files',
    // Si falta alguno, la compilación falla.
    async generateBundle() {
      const { readFile } = await import('node:fs/promises');
      for (const fileName of FILES) this.emitFile({ type: 'asset', fileName, source: await readFile(source(fileName)) });
    },
    // En desarrollo no hay compilación: se sirven del repositorio.
    configureServer(server) {
      server.middlewares.use(async (request, response, next) => {
        const name = FILES.find((file) => request.url?.split('?')[0] === `/${file}`);
        if (!name) return next();
        const { readFile } = await import('node:fs/promises');
        response.setHeader('Content-Type', 'text/plain; charset=utf-8');
        response.end(await readFile(source(name)));
      });
    },
  };
}
