// Enviar la pregunta del Asistente IA con Enter (Shift+Enter = salto de línea)
// y mantener el chat desplazado al último mensaje.
document.addEventListener("keydown", function (e) {
    if (e.key === "Escape") {
        var v = document.getElementById("ventana-asistente-ia");
        var x = document.getElementById("cerrar-asistente-ia");
        if (v && x && getComputedStyle(v).display !== "none") { x.click(); }
        return;
    }
    if (e.target && e.target.id === "input-pregunta-gemini-flotante" && e.key === "Enter" && !e.shiftKey) {
        e.preventDefault();
        var btn = document.getElementById("btn-consultar-gemini-flotante");
        if (btn && !btn.disabled) { setTimeout(function () { btn.click(); }, 50); }
    }
});

new MutationObserver(function () {
    var h = document.getElementById("historial-visible-gemini-flotante");
    if (h && h.dataset.n !== String(h.childElementCount)) {
        h.dataset.n = String(h.childElementCount);
        h.scrollTop = h.scrollHeight;
    }
}).observe(document.documentElement, { childList: true, subtree: true });
