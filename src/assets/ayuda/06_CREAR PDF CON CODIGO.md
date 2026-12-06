# :file-code: Crear PDF con código

Escribe un documento como código de **pdfmake**, o créalo con el panel **Diseño** sin escribir código, y míralo mientras lo haces: cartas, facturas, informes con índice, tablas… Cuando esté listo, ábrelo en el visor para guardarlo, anotarlo o firmarlo.

Se abre desde la tarjeta **Crear PDF con código** de Inicio o desde el menú principal.


## La pestaña

* **A la izquierda, el código o el diseño** (el selector **Código | Diseño**, ver más abajo). El código colorea cada parte, sugiere las propiedades de pdfmake mientras escribes (`Ctrl+Espacio` las muestra) y marca los errores en su línea.
* **A la derecha, la vista previa.** Se actualiza sola al dejar de escribir. Muestra las primeras 30 páginas.
* **Plantillas:** primeros pasos, carta, factura e informe con índice. Cargar una sustituye el código; `Ctrl+Z` lo recupera.
* **Insertar imagen:** elige una imagen y se escribe en el código donde está el cursor (con el panel Diseño a la vista, se añade debajo del bloque elegido). En el editor se ve como una etiqueta («🖼 imagen · 34 KB») en vez de su texto, que es muy largo.
* **Referencia de pdfmake:** abre la documentación de pdfmake en el navegador.
* **Abrir en el visor:** abre el PDF como documento nuevo. Allí se guarda con **Guardar como**, y se puede anotar, firmar, proteger con contraseña…

En el móvil, el código, el diseño y la vista previa van en tres pestañas.

El código se recuerda en este equipo: al volver a abrir la pestaña sigue ahí.

## El panel Diseño

Con **Diseño** el documento se edita sin escribir código. Es el mismo documento: lo que cambias aquí se escribe en el código, y lo que escribes en el código aparece aquí. Puedes pasar de uno a otro cuando quieras.

* **Estructura** (arriba): la página y los bloques del documento, en orden: títulos, párrafos, imágenes, listas, tablas, columnas, saltos de página… Los bloques de dentro de unas columnas o de un grupo van debajo, con sangría.
* **Añadir:** un título, un párrafo, una imagen, una lista, una tabla, columnas o un salto de página, debajo del bloque elegido.
* **Subir, Bajar, Duplicar y Eliminar** el bloque elegido.
* **Propiedades** (abajo), según el bloque:
  * **texto:** el contenido, el estilo, el tamaño, negrita, cursiva, subrayado, color y alineación;
  * **imagen:** cambiarla, el ancho y la alineación;
  * **lista:** los elementos (uno por línea) y si es numerada;
  * **tabla:** las celdas, añadir o quitar filas y columnas, las filas de encabezado y los bordes;
  * en todos: los márgenes y si empieza en una página nueva.
* **Página y documento:** el título y el autor del PDF, el tamaño del papel, la orientación, los márgenes, la fuente, el tamaño de letra, el encabezado y el pie (con `{page}` y `{pages}` para el número de página).

Al cambiar de **Código** a **Diseño** queda elegido el bloque donde estaba el cursor; al volver, el bloque elegido aparece seleccionado en el código. **Ctrl+Z** (en el código) deshace también lo hecho en el panel.

Los comentarios y el orden del código se conservan: el panel solo cambia el trozo de lo que editas. Lo que el panel no sabe editar (un texto con trozos de estilos distintos, un dibujo, un índice…) se cambia en el código con **Ver en el código**. Si el código tiene un error de sintaxis, el panel espera a que se corrija.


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
