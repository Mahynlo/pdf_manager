# :file-code: Crear PDF con código

Escribe un documento como código de **pdfmake** y míralo mientras escribes: cartas, facturas, informes con índice, tablas… Cuando esté listo, ábrelo en el visor para guardarlo, anotarlo o firmarlo.

Se abre desde la tarjeta **Crear PDF con código** de Inicio o desde el menú principal.


## La pestaña

* **A la izquierda, el código.** Colorea cada parte, sugiere las propiedades de pdfmake mientras escribes (`Ctrl+Espacio` las muestra) y marca los errores en su línea.
* **A la derecha, la vista previa.** Se actualiza sola al dejar de escribir. Muestra las primeras 30 páginas.
* **Plantillas:** primeros pasos, carta, factura e informe con índice. Cargar una sustituye el código; `Ctrl+Z` lo recupera.
* **Insertar imagen:** elige una imagen y se escribe en el código donde está el cursor. En el editor se ve como una etiqueta («🖼 imagen · 34 KB») en vez de su texto, que es muy largo.
* **Referencia de pdfmake:** abre la documentación de pdfmake en el navegador.
* **Abrir en el visor:** abre el PDF como documento nuevo. Allí se guarda con **Guardar como**, y se puede anotar, firmar, proteger con contraseña…

En el móvil, el código y la vista previa van en dos pestañas.

El código se recuerda en este equipo: al volver a abrir la pestaña sigue ahí.


## Cómo se escribe

El código es **JSON5**: un objeto con el contenido y las opciones del documento. Admite comentarios (`//`), comillas simples, nombres sin comillas y una coma al final.

```
{
  info: { title: 'Mi carta' },      // el título es también el nombre del PDF
  pageSize: 'A4',
  content: [
    { text: 'Hola', fontSize: 20, bold: true },
    'Un párrafo normal.',
    { ul: ['Uno', 'Dos'] },
  ],
  footer: { text: 'Página {page} de {pages}', alignment: 'center' },
}
```

Lo más usado:

| Para | Se escribe |
|---|---|
| Un párrafo | `'texto'` o `{ text: 'texto', bold: true, color: '#1E40AF' }` |
| Estilos con nombre | `styles: { titulo: { fontSize: 18 } }` y `{ text: '…', style: 'titulo' }` |
| Listas | `{ ul: [...] }` (viñetas) o `{ ol: [...] }` (numerada) |
| Tablas | `{ table: { headerRows: 1, widths: ['*', 'auto'], body: [[…], […]] } }` |
| Columnas | `{ columns: ['izquierda', 'derecha'] }` |
| Salto de página | `{ text: '…', pageBreak: 'before' }` |
| Índice | `{ toc: { title: { text: 'Índice' } } }` y `tocItem: true` en cada título |
| Número de página | `{page}` y `{pages}` en `header` o `footer` |
| Fuente | `defaultStyle: { font: 'Times' }`: **Roboto** (la de siempre), **Helvetica**, **Times** o **Courier** |

Todo lo demás está en la referencia de pdfmake.


## Lo que no se puede

* **Código JavaScript:** solo datos. pdfmake admite funciones (por ejemplo, un pie distinto en cada página), pero aquí el código nunca se ejecuta, por seguridad. Para el número de página están `{page}` y `{pages}`.
* **Imágenes o fuentes de internet:** no se descarga nada. Las imágenes se insertan con **Insertar imagen** y van dentro del código.
* **Otras fuentes:** solo las cuatro de la tabla.


## Si algo falla

* **Error de sintaxis** (falta una coma, unas comillas, una llave…): debajo del código se indica la línea y la columna, y el sitio se subraya en rojo. **Ir al error** lleva el cursor allí. La vista previa se queda con la última versión correcta, atenuada.
* **pdfmake no pudo crear el PDF:** el código es válido pero algo no encaja, por ejemplo una fuente que no existe o un nombre de estilo mal escrito. El mensaje de pdfmake dice qué.
* **Tarda demasiado:** un documento muy largo o con imágenes muy grandes. Se para a los 30 segundos.
