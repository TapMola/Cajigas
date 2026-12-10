import argparse
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote, urlsplit


ROOT = Path(__file__).resolve().parents[1]
VCARD = "/maria-belzunce-cajigas.vcf"
PUBLIC_FILES = {"/", "/index.html", "/styles.css", "/location.js", VCARD}


class CardHandler(SimpleHTTPRequestHandler):
    extensions_map = {
        **SimpleHTTPRequestHandler.extensions_map,
        ".vcf": "text/vcard; charset=utf-8",
    }

    def send_head(self):
        path = unquote(urlsplit(self.path).path)
        parts = path.split("/")
        public_asset = (
            len(parts) == 3 and parts[1] == "assets"
            and bool(parts[2]) and not parts[2].startswith(".")
        )
        if path not in PUBLIC_FILES and not public_asset:
            self.send_error(404)
            return None
        return super().send_head()

    def end_headers(self):
        if urlsplit(self.path).path == VCARD:
            self.send_header("Content-Disposition", 'attachment; filename="maria-belzunce-cajigas.vcf"')
        super().end_headers()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Vista previa local de la tarjeta TapMola")
    parser.add_argument("--port", type=int, default=4175)
    args = parser.parse_args()
    handler = partial(CardHandler, directory=ROOT)
    with ThreadingHTTPServer(("127.0.0.1", args.port), handler) as server:
        print(f"Tarjeta disponible en http://127.0.0.1:{server.server_port}/", flush=True)
        server.serve_forever()
