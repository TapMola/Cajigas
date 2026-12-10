import argparse
from functools import partial
from html import escape
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from io import BytesIO
from string import Template
from urllib.parse import unquote, urlsplit

from build import ROOT, SOURCE, full_name, generated_files, image_paths, load_family


VCARD_MIME = "text/vcard; charset=utf-8"


def comparison_page(people):
    cards = []
    for slug, person in people.items():
        name = escape(full_name(person))
        cards.append(
            f'      <article style="--preview-color: {person["color"]}">\n'
            f'        <a href="../{slug}/" target="_blank" rel="noopener noreferrer">{name}</a>\n'
            f'        <iframe src="../{slug}/" title="Tarjeta de {name}" allow="web-share; clipboard-write"></iframe>\n'
            "      </article>"
        )
    template = Template((SOURCE / "compare.html").read_text(encoding="utf-8"))
    return template.substitute(cards="\n".join(cards)).encode("utf-8")


class CardHandler(SimpleHTTPRequestHandler):
    extensions_map = {
        **SimpleHTTPRequestHandler.extensions_map, ".vcf": VCARD_MIME,
        ".webmanifest": "application/manifest+json",
    }

    def __init__(self, *args, public_paths, comparison, **kwargs):
        self.public_paths = public_paths
        self.comparison = comparison
        super().__init__(*args, **kwargs)

    def send_head(self):
        path = unquote(urlsplit(self.path).path)
        if path == "/comparar":
            self.send_response(301)
            self.send_header("Location", "/comparar/")
            self.end_headers()
            return None
        if path == "/comparar/":
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(self.comparison)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Robots-Tag", "noindex, nofollow")
            self.end_headers()
            return BytesIO(self.comparison)
        if path not in self.public_paths:
            self.send_error(404)
            return None
        return super().send_head()

    def end_headers(self):
        path = unquote(urlsplit(self.path).path)
        if path in self.public_paths and path.endswith(".vcf"):
            filename = path.rsplit("/", 1)[-1]
            self.send_header("Content-Disposition", f'attachment; filename="{filename}"')
        super().end_headers()


def main():
    parser = argparse.ArgumentParser(description="Vista previa privada de las tarjetas TapMola")
    parser.add_argument("--port", type=int, default=4181)
    args = parser.parse_args()
    family = load_family()
    generated = dict(generated_files(family))
    images = list(image_paths(family))
    if (any(not path.is_file() or path.read_bytes() != content for path, content in generated.items())
            or any(not path.is_file() for path in images)):
        parser.exit(1, "Regenera los archivos con python3 scripts/build.py antes de abrir la vista previa.\n")
    public_paths = {
        "/", "/styles.css", "/card-tools.js", "/sw.js", "/assets/mulish-latin.woff2",
        *("/" + path.relative_to(ROOT).as_posix() for path in (*generated, *images)),
    }
    for slug in family["people"]:
        public_paths.update((f"/{slug}", f"/{slug}/"))
    handler = partial(
        CardHandler, directory=ROOT, public_paths=public_paths,
        comparison=comparison_page(family["people"]),
    )
    with ThreadingHTTPServer(("127.0.0.1", args.port), handler) as server:
        print(f"Comparativa privada: http://127.0.0.1:{server.server_port}/comparar/", flush=True)
        server.serve_forever()


if __name__ == "__main__":
    main()
