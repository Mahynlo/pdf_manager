// Proyectos de código abierto que lleva la app (Configuración → Acerca de → Licencias de terceros).
// Las licencias son las que declara cada paquete en la versión que fijan pyproject.toml/uv.lock y
// package.json: revisarlas al añadir o actualizar una dependencia. Nada con copyleft fuerte (GPL,
// AGPL): ver docs/web/arquitectura.md. Los textos completos: installer/licenses.py.
import type { Texts } from '$texts';

export interface License {
  name: string;
  use: keyof Texts['settings']['licenses']['uses'];
  license: string;
  url: string;
}

export const LICENSES: License[] = [
  { name: 'PDFium', use: 'pdfium', license: 'BSD-3-Clause / Apache-2.0', url: 'https://pdfium.googlesource.com/pdfium/' },
  { name: 'pypdfium2', use: 'pdfium', license: 'BSD-3-Clause / Apache-2.0', url: 'https://github.com/pypdfium2-team/pypdfium2' },
  { name: 'EmbedPDF', use: 'embedpdf', license: 'MIT', url: 'https://github.com/embedpdf/embed-pdf-viewer' },
  { name: 'Svelte', use: 'svelte', license: 'MIT', url: 'https://github.com/sveltejs/svelte' },
  { name: 'Lucide', use: 'lucide', license: 'ISC', url: 'https://lucide.dev' },
  { name: 'pywebview', use: 'pywebview', license: 'BSD-3-Clause', url: 'https://github.com/r0x0r/pywebview' },
  { name: 'Python', use: 'pywebview', license: 'PSF-2.0', url: 'https://www.python.org' },
  { name: 'Pyodide', use: 'pyodide', license: 'MPL-2.0', url: 'https://github.com/pyodide/pyodide' },
  { name: 'ONNX Runtime', use: 'onnxruntime', license: 'MIT', url: 'https://github.com/microsoft/onnxruntime' },
  { name: 'PaddleOCR', use: 'paddleocr', license: 'Apache-2.0', url: 'https://github.com/PaddlePaddle/PaddleOCR' },
  { name: 'NumPy', use: 'numpy', license: 'BSD-3-Clause', url: 'https://numpy.org' },
  { name: 'OpenAI Python', use: 'openai', license: 'Apache-2.0', url: 'https://github.com/openai/openai-python' },
  { name: 'Pydantic', use: 'pydantic', license: 'MIT', url: 'https://github.com/pydantic/pydantic' },
  { name: 'pdfmake', use: 'pdfmake', license: 'MIT', url: 'https://github.com/bpampuch/pdfmake' },
  { name: 'PDFKit', use: 'pdfmake', license: 'MIT', url: 'https://github.com/foliojs/pdfkit' },
  { name: 'Roboto', use: 'roboto', license: 'OFL-1.1', url: 'https://github.com/googlefonts/roboto-3-classic' },
  { name: 'CodeMirror', use: 'codemirror', license: 'MIT', url: 'https://codemirror.net' },
  { name: 'JSON5', use: 'codemirror', license: 'MIT', url: 'https://github.com/json5/json5' },
  { name: 'markdown-it-py', use: 'markdown', license: 'MIT', url: 'https://github.com/executablebooks/markdown-it-py' },
];
