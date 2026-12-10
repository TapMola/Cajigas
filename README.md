# Familia Cajigas · tarjetas NFC TapMola

Cinco tarjetas estáticas con una plantilla y una hoja de estilos compartidas. Las rutas relativas mantienen la compatibilidad con GitHub Pages en un subdirectorio del repositorio. Los archivos HTML y vCard generados se versionan para que GitHub Pages pueda servirlos sin backend ni un flujo de compilación adicional. La raíz sigue abriendo la tarjeta de María para conservar el acceso desde enlaces y tarjetas NFC anteriores.

## Vista previa privada

```sh
python3 scripts/build.py
python3 scripts/serve.py
```

[Comparar las cinco tarjetas en local](http://127.0.0.1:4181/comparar/). La comparativa solo existe en el servidor local de Python, que escucha en `127.0.0.1`.

- [María](http://127.0.0.1:4181/maria/)
- [Rodrigo](http://127.0.0.1:4181/rodrigo/)
- [Manuela](http://127.0.0.1:4181/manuela/)
- [Mariana](http://127.0.0.1:4181/mariana/)
- [Paula](http://127.0.0.1:4181/paula/)

## Añadir o editar una tarjeta

1. Edita `_family/people.json`. La clave de cada persona define su ruta. Añade el nombre, el cargo, el color inferior, el teléfono internacional, el correo y LinkedIn. La empresa, la ciudad y los datos de trabajo son opcionales.
2. Ejecuta `python3 scripts/build.py` para regenerar el HTML y la vCard 3.0 UTF-8 de cada persona desde el mismo origen. Reinicia el servidor local si cambia la lista de personas.
3. Ejecuta `python3 scripts/build.py --check` para comprobar que los archivos generados coinciden con la configuración.

`_family/card.html` define la estructura compartida. `styles.css` define la cabecera beige y granate, el marco y el botón. El color personal se aplica mediante `--panel-bg`, con contraste asignado al generar la tarjeta. Mulish se sirve desde `assets/`. Quedan reservados el azul intenso `#2457C5`, el verde oliva `#556B2F` y el amarillo mostaza `#D4A428`.

La referencia del diseño aprobado de María es `#new-beige-granate` en la revisión `8f81ad0`.

## Ubicación

La configuración pública admite ciudad y país. El enlace de Maps muestra únicamente esa ubicación general cuando se ha especificado. Las direcciones completas facilitadas se guardan en archivos privados excluidos de Git y del servidor local. El generador no las lee y las vCards no contienen campos de dirección.
