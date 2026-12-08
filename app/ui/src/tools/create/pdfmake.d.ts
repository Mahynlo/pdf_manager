// Las fuentes estándar de pdfmake no traen tipos (@types/pdfmake solo declara vfs_fonts).
declare module 'pdfmake/build/standard-fonts/*' {
  import type { TFontContainer } from 'pdfmake/interfaces';

  const container: TFontContainer;
  export default container;
}
