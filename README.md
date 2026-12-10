# María Belzunce Cajigas · tarjeta NFC TapMola

Tarjeta estática con rutas relativas, compatible con GitHub Pages sin proceso de compilación.

## Vista previa local

```sh
python3 scripts/serve.py
```

Abre http://127.0.0.1:4175/. El servidor escucha en la interfaz local y entrega la vCard como archivo adjunto.

## Retrato

Sustituye `assets/retrato.jpg` por la fotografía definitiva en JPEG. Utiliza una proporción de 5:6, con el sujeto centrado. La imagen actual mide 360 × 432 píxeles. La tarjeta conserva el encuadre si el nuevo archivo tiene otras proporciones.

## Ubicación

La vista inicial abre Madrid en Google Maps. La dirección facilitada se conserva localmente en `.postal-address`, excluido de Git y de la vista previa HTTP. Cuando se apruebe que sea pública, copia su valor en `publicPostalAddress` en `location.js`. No hace falta modificar el HTML ni la vCard para activar el enlace.
