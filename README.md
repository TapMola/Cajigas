# Familia Cajigas · tarjetas NFC TapMola

Ocho tarjetas estáticas con una plantilla y una hoja de estilos compartidas. Las rutas relativas mantienen la compatibilidad con GitHub Pages en un subdirectorio del repositorio. Los archivos HTML y vCard generados se versionan para que GitHub Pages pueda servirlos sin backend ni un flujo de compilación adicional. La raíz sigue abriendo la tarjeta de María para conservar el acceso desde enlaces y tarjetas NFC anteriores.

## Vista previa privada

```sh
python3 scripts/serve.py
```

[Comparar las ocho tarjetas en local](http://127.0.0.1:4181/comparar/). La comparativa solo existe en el servidor local de Python, que escucha en `127.0.0.1`.

- [María](http://127.0.0.1:4181/maria/)
- [Rodrigo](http://127.0.0.1:4181/rodrigo/)
- [Manuela](http://127.0.0.1:4181/manuela/)
- [Mariana](http://127.0.0.1:4181/mariana/)
- [Paula](http://127.0.0.1:4181/paula/)
- [Lucía](http://127.0.0.1:4181/lucia/)
- [Olivia](http://127.0.0.1:4181/olivia/)
- [Arantza](http://127.0.0.1:4181/arantza/)

## Añadir o editar una tarjeta

Para regenerar los archivos, prepara una vez el entorno de compilación con Python 3.13.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r scripts/requirements-build.txt
```

1. Edita `_family/people.json`. La clave de cada persona define su ruta. Añade el nombre, el cargo, el color inferior, el teléfono internacional y el correo. LinkedIn, la empresa, la ciudad, el curso y los datos de trabajo son opcionales.
2. Ejecuta `.venv/bin/python scripts/build.py` para regenerar el HTML, la vCard 3.0, el manifest y las imágenes de cada persona. Reinicia el servidor local cuando cambie la lista de archivos.
3. Ejecuta `.venv/bin/python scripts/build.py --check` para comprobar que los archivos generados coinciden con la configuración.

`_family/card.html` define la estructura compartida. `styles.css` define la cabecera beige y granate, el marco y el botón. El color personal se aplica mediante `--panel-bg`, con contraste asignado al generar la tarjeta. Mulish se sirve desde `assets/`.

La referencia del diseño aprobado de María es `#new-beige-granate` en la revisión `8f81ad0`.

## Pantalla de inicio, compartir y QR

Cada ruta tiene un manifest independiente con visualización `standalone` y un icono de Mulish en el color de la tarjeta. La raíz abre la ruta individual de María para que ambas direcciones lleven a la misma tarjeta.

En un iPhone, abre la tarjeta publicada en Safari y toca Compartir, Añadir a pantalla de inicio y Añadir. Activa «Abrir como app web» si Safari muestra la opción. [Instrucciones de Apple](https://support.apple.com/es-es/guide/iphone/iphea86e5236/ios).

`public_base` en `_family/people.json` define la base HTTPS de los enlaces para compartir y los QR, incluso en la vista previa local. Si cambia la URL de publicación, actualiza ese valor y regenera las tarjetas. Los QR y los iconos se generan durante la compilación. El service worker compartido limita la caché a la ruta de cada persona y a los recursos que necesita.

## Ubicación

La configuración pública admite ciudad y país. El enlace de Maps muestra únicamente esa ubicación general cuando se ha especificado. Las direcciones completas facilitadas se guardan en archivos privados excluidos de Git y del servidor local. El generador no las lee y las vCards no contienen campos de dirección.
