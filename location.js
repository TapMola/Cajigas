// Añade la dirección aprobada aquí para que el enlace de Maps la haga pública.
const publicPostalAddress = "";

if (publicPostalAddress.trim()) {
  const locationLink = document.querySelector("#location");
  const mapsUrl = new URL(locationLink.href);
  mapsUrl.searchParams.set("query", publicPostalAddress);
  locationLink.href = mapsUrl.href;
  locationLink.setAttribute("aria-label", "Ubicación: dirección en Google Maps");
}
