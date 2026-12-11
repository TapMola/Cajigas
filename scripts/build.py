import argparse
import json
import re
from html import escape
from itertools import chain
from pathlib import Path
from string import Template
from urllib.parse import quote, urljoin, urlsplit


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "_family"
PALE_TEXT = "#fdfbf5"
DARK_TEXT = "#120a08"
ICON_SIZES = (180, 192, 512)


def normalized_phone(value):
    phone = re.sub(r"[ ()-]", "", value)
    if not re.fullmatch(r"\+[1-9][0-9]{6,14}", phone):
        raise ValueError(f"Número internacional no válido: {value}")
    return phone


def linkedin_url(value):
    url = urlsplit(value)
    if url.scheme != "https" or not url.hostname or not url.hostname.endswith(".linkedin.com"):
        raise ValueError("El perfil de LinkedIn debe usar HTTPS y el dominio linkedin.com")
    return quote(value, safe=":/%?=&")


def load_family():
    family = json.loads((SOURCE / "people.json").read_text(encoding="utf-8"))
    public_base = urlsplit(family["public_base"])
    if (public_base.scheme != "https" or not public_base.hostname
            or public_base.query or public_base.fragment or not public_base.path.endswith("/")):
        raise ValueError("La base pública debe ser una URL HTTPS que termine en /")
    people = family["people"]
    if family["primary"] not in people:
        raise ValueError("La tarjeta principal debe corresponder a una persona registrada")
    for slug, person in people.items():
        if not re.fullmatch(r"[a-z][a-z0-9-]*", slug) or slug in {"assets", "comparar", "scripts"}:
            raise ValueError(f"Ruta de tarjeta no válida: {slug}")
        if not re.fullmatch(r"#[a-fA-F0-9]{6}", person["color"]):
            raise ValueError(f"Color no válido en {slug}")
        if person.get("linkedin"):
            linkedin_url(person["linkedin"])
        for contact in (person, person.get("work", {})):
            if contact:
                normalized_phone(contact["phone"])
                if not re.fullmatch(r"[^\s@<>]+@[^\s@<>]+\.[^\s@<>]+", contact["email"]):
                    raise ValueError(f"Correo no válido en {slug}")
    return family


def full_name(person):
    return f'{person["given_name"]} {person["family_name"]}'


def luminance(color):
    channels = [int(color[start:start + 2], 16) / 255 for start in (1, 3, 5)]
    linear = [
        channel / 12.92 if channel <= 0.04045 else ((channel + 0.055) / 1.055) ** 2.4
        for channel in channels
    ]
    return sum(channel * weight for channel, weight in zip(linear, (0.2126, 0.7152, 0.0722)))


def contrast(foreground, background):
    dark, light = sorted((luminance(foreground), luminance(background)))
    return (light + 0.05) / (dark + 0.05)


def card_palette(color):
    if contrast(PALE_TEXT, color) >= 4.5:
        foreground = PALE_TEXT
        palette = " high-contrast" if contrast(PALE_TEXT, color) < 6 else ""
    else:
        foreground = DARK_TEXT
        palette = " dark-panel-text"
    return palette, f"--panel-bg: {color}; --panel-ink: {foreground}"


def link(label, url, external=False, context=""):
    target = ' target="_blank" rel="noopener noreferrer"' if external else ""
    label_markup = escape(label)
    if context:
        label_markup += f' <span class="contact-context">{escape(context)}</span>'
    return f'<a href="{escape(url)}"{target}>{label_markup}</a>'


def affiliation(person):
    organization = escape(person.get("organization", ""))
    city = person.get("city")
    items = [f"<span>{organization}</span>"] if organization else []
    if person.get("course"):
        if items:
            items.append('<span aria-hidden="true">·</span>')
        items.append(f'<span>{escape(person["course"])}</span>')
    if city:
        if items:
            items.append('<span aria-hidden="true">·</span>')
        query = ", ".join(filter(None, (city, person.get("country"))))
        maps = f"https://www.google.com/maps/search/?api=1&amp;query={quote(query)}"
        items.append(
            f'<a class="location" href="{maps}" target="_blank" rel="noopener noreferrer" '
            f'aria-label="Ubicación: {escape(city)} en Google Maps">{escape(city)}</a>'
        )
    return f'        <p class="affiliation">{" ".join(items)}</p>' if items else ""


def public_url(family, slug):
    return urljoin(family["public_base"], f"{slug}/")


def icon_version(person):
    return person["color"][1:].lower()


def render_manifest(person, canonical):
    manifest = {
        "id": urlsplit(canonical).path,
        "name": full_name(person),
        "short_name": person["given_name"],
        "lang": "es",
        "start_url": "./",
        "scope": "./",
        "display": "standalone",
        "background_color": "#f7f6f0",
        "theme_color": "#f7f6f0",
        "icons": [
            {
                "src": f"icon-{size}.png?v={icon_version(person)}",
                "sizes": f"{size}x{size}",
                "type": "image/png",
                "purpose": "any",
            }
            for size in ICON_SIZES
        ],
    }
    return (json.dumps(manifest, ensure_ascii=False, indent=2) + "\n").encode("utf-8")


def render_card(person, template, canonical, vcard):
    name = full_name(person)
    phone = normalized_phone(person["phone"])
    work = person.get("work")
    actions = []
    if person.get("linkedin"):
        actions.append(link("LinkedIn", linkedin_url(person["linkedin"]), external=True))
    actions += [
        link("WhatsApp", f"https://wa.me/{phone[1:]}", external=True),
        link("Llamar", f"tel:{phone}", context="Personal" if work else ""),
        link("Correo", f'mailto:{person["email"]}', context="Personal" if work else ""),
    ]
    if work:
        actions += [
            link("Llamar", f'tel:{normalized_phone(work["phone"])}', context="Profesional"),
            link("Correo", f'mailto:{work["email"]}', context="Profesional"),
        ]
    details = ", ".join(
        person[key] for key in ("title", "organization", "course", "city") if person.get(key)
    )
    palette, theme = card_palette(person["color"])
    if person.get("strong_dividers"):
        palette += " strong-dividers"
    return template.substitute(
        name=escape(name), description=escape(f"Tarjeta de contacto de {name}. {details}."),
        title=escape(person["title"]), title_language=escape(person.get("title_language", "es")),
        affiliation=affiliation(person), palette=palette, theme=theme, vcard=vcard,
        canonical=escape(canonical), app_name=escape(person["given_name"]),
        icon_version=icon_version(person),
        actions="\n".join(f"          <li>{action}</li>" for action in actions),
    )


def vcard_text(value):
    return (
        value.replace("\\", "\\\\").replace("\r\n", "\n").replace("\r", "\n")
        .replace("\n", "\\n").replace(";", "\\;").replace(",", "\\,")
    )


def fold_vcard_line(line):
    parts = [""]
    byte_count = 0
    for character in line:
        width = len(character.encode("utf-8"))
        if byte_count + width > 75:
            parts.append(" ")
            byte_count = 1
        parts[-1] += character
        byte_count += width
    return "\r\n".join(parts)


def render_vcard(person):
    lines = [
        "BEGIN:VCARD",
        "VERSION:3.0",
        f'N:{vcard_text(person["family_name"])};{vcard_text(person["given_name"])};;;',
        f"FN:{vcard_text(full_name(person))}",
    ]
    if person.get("organization"):
        lines.append(f'ORG:{vcard_text(person["organization"])}')
    lines.append(f'TITLE:{vcard_text(person["title"])}')
    work = person.get("work")
    personal_phone = "HOME,CELL,VOICE" if work else "CELL,VOICE"
    personal_email = "HOME,INTERNET" if work else "INTERNET"
    lines += [
        f'TEL;TYPE={personal_phone}:{normalized_phone(person["phone"])}',
        f'EMAIL;TYPE={personal_email}:{person["email"]}',
    ]
    if work:
        lines += [
            f'TEL;TYPE=WORK,CELL,VOICE:{normalized_phone(work["phone"])}',
            f'EMAIL;TYPE=WORK,INTERNET:{work["email"]}',
        ]
    if person.get("course"):
        lines.append(f'NOTE:{vcard_text(person["course"])}')
    if person.get("linkedin"):
        lines.append(f'URL:{linkedin_url(person["linkedin"])}')
    lines.append("END:VCARD")
    return ("\r\n".join(map(fold_vcard_line, lines)) + "\r\n").encode("utf-8")


def generated_files(family):
    template = Template((SOURCE / "card.html").read_text(encoding="utf-8"))
    people = family["people"]
    for slug, person in people.items():
        canonical = public_url(family, slug)
        vcard = f"{slug}.vcf"
        yield ROOT / slug / "index.html", render_card(person, template, canonical, vcard).encode("utf-8")
        yield ROOT / slug / vcard, render_vcard(person)
        yield ROOT / slug / "manifest.webmanifest", render_manifest(person, canonical)
    primary_slug = family["primary"]
    primary = people[primary_slug]
    legacy_vcard = "Cajigas.vcf"
    entry = Template((SOURCE / "entry.html").read_text(encoding="utf-8"))
    yield ROOT / "index.html", entry.substitute(
        name=escape(full_name(primary)), destination=f"./{primary_slug}/",
        canonical=escape(public_url(family, primary_slug)),
    ).encode("utf-8")
    yield ROOT / legacy_vcard, render_vcard(primary)


def image_paths(family):
    for slug in family["people"]:
        for size in ICON_SIZES:
            yield ROOT / slug / f"icon-{size}.png"
        yield ROOT / slug / "qr.png"


def generated_images(family):
    from pwa_images import icon_png, load_mulish, main_icon, qr_png

    font = load_mulish(ROOT / "assets" / "mulish-latin.woff2")
    for slug, person in family["people"].items():
        initials = "".join(word[0] for word in full_name(person).split()).upper()
        color = person["color"]
        foreground = PALE_TEXT if contrast(PALE_TEXT, color) >= 4.5 else DARK_TEXT
        icon = main_icon(font, initials, color, foreground)
        for size in ICON_SIZES:
            yield ROOT / slug / f"icon-{size}.png", icon_png(icon, size)
        yield ROOT / slug / "qr.png", qr_png(public_url(family, slug))


def main():
    parser = argparse.ArgumentParser(description="Genera las tarjetas estáticas de la familia Cajigas")
    parser.add_argument("--check", action="store_true", help="Comprueba los archivos sin escribirlos")
    args = parser.parse_args()
    stale = []
    family = load_family()
    for path, content in chain(generated_files(family), generated_images(family)):
        if path.is_file() and path.read_bytes() == content:
            continue
        if args.check:
            stale.append(str(path.relative_to(ROOT)))
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(content)
    if stale:
        parser.exit(1, "Regenera estos archivos con python3 scripts/build.py:\n" + "\n".join(stale) + "\n")


if __name__ == "__main__":
    main()
