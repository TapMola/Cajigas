const tools = document.querySelector(".card-tools");
const canonical = document.querySelector('link[rel="canonical"]').href;
const shareLink = document.querySelector("#share-link");
const shareStatus = document.querySelector("#share-status");
const nativeShare = document.querySelector("#share-native");
const qrImage = document.querySelector(".card-qr");
const shareData = { title: document.querySelector("#name").textContent, url: canonical };

if (typeof document.querySelector("#install-dialog").showModal === "function") {
  const standalone = navigator.standalone || matchMedia("(display-mode: standalone)").matches;
  document.querySelector(".install-help").hidden = standalone;
  nativeShare.hidden = typeof navigator.share !== "function"
    || (typeof navigator.canShare === "function" && !navigator.canShare(shareData));

  tools.querySelectorAll("button").forEach((button) => {
    const dialog = document.getElementById(button.getAttribute("aria-controls"));
    button.addEventListener("click", () => {
      shareStatus.textContent = "";
      if (dialog.id === "qr-dialog" && !qrImage.hasAttribute("src")) {
        qrImage.src = qrImage.dataset.src;
      }
      dialog.showModal();
    });
  });
  tools.hidden = false;
}

nativeShare.addEventListener("click", async () => {
  try {
    await navigator.share(shareData);
  } catch (error) {
    if (error.name !== "AbortError") {
      shareStatus.textContent = "Puedes copiar el enlace de la tarjeta.";
    }
  }
});

document.querySelector("#copy-link").addEventListener("click", async () => {
  try {
    await navigator.clipboard.writeText(canonical);
    shareStatus.textContent = "Enlace copiado.";
  } catch {
    shareLink.focus();
    shareLink.select();
    shareStatus.textContent = "Selecciona y copia el enlace.";
  }
});

if ("serviceWorker" in navigator && window.isSecureContext) {
  const scope = new URL("./", location.href);
  const worker = new URL("../sw.js", scope);
  navigator.serviceWorker.register(worker, { scope: scope.pathname }).catch((error) => {
    console.warn("No se pudo preparar la tarjeta para abrirla sin conexión.", error);
  });
}
