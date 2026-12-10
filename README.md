# María Belzunce Cajigas · tarjeta NFC TapMola

Tarjeta estática con rutas relativas, compatible con GitHub Pages sin proceso de compilación.

## Vista previa local

```sh
python3 scripts/serve.py
```

El servidor escucha en la interfaz local y entrega la vCard como archivo adjunto. Todas las vistas usan el mismo HTML y los mismos accesos.

- [Beige arena](http://127.0.0.1:4175/#arena)
- [Azul claro](http://127.0.0.1:4175/#azul)
- [Gris perla](http://127.0.0.1:4175/#perla)
- [Prueba con cabecera azul marino](http://127.0.0.1:4175/#new)
- [Modern Stationery](http://127.0.0.1:4175/#design)
- [Beige arena con texto granate](http://127.0.0.1:4175/#arena-granate)
- [Azul claro con texto granate](http://127.0.0.1:4175/#azul-granate)
- [Diseño `#new` con texto granate](http://127.0.0.1:4175/#new-granate)
- [Diseño `#new` bicolor beige y granate](http://127.0.0.1:4175/#new-beige-granate)

## Paleta

Las variables `--sand`, `--blue` y `--pearl` de `styles.css` definen los tres fondos. Cambia `--card-color` en `:root` para elegir el color que se muestra al abrir la tarjeta sin fragmento. `--ink` define el texto y las variables `--rule`, `--hover` y `--pressed` definen las líneas y los estados de interacción.

Para reutilizar Modern Stationery con otra combinación cromática, cambia `--stationery-top` y `--stationery-bottom` en el bloque de `#design` en `styles.css`. El color superior se repite en el botón de guardar contacto.

Mulish se sirve desde `assets/` con su licencia incluida. [Licencia de Mulish en Google Fonts](https://raw.githubusercontent.com/google/fonts/main/ofl/mulish/OFL.txt).

## Ubicación

La vista inicial abre Madrid en Google Maps. La dirección facilitada se conserva localmente en `.postal-address`, excluido de Git y de la vista previa HTTP. Cuando se apruebe que sea pública, copia su valor en `publicPostalAddress` en `location.js`. No hace falta modificar el HTML ni la vCard para activar el enlace.
