// Clic en una figura o radiografía → se abre ampliada. Clic o Esc → se cierra.
(function () {
    var SELECTOR = "#contenido-principal .figura-rx img, #contenido-principal .xrv-img, " +
                   "#contenido-principal .actividad-imagen, #contenido-principal .rx-visor img";

    function cerrar() {
        var v = document.getElementById("visor-ampliado");
        if (v) { v.remove(); }
    }

    document.addEventListener("click", function (e) {
        var img = e.target.closest ? e.target.closest(SELECTOR) : null;
        if (!img || img.tagName !== "IMG") {
            if (e.target.closest && e.target.closest("#visor-ampliado")) { cerrar(); }
            return;
        }
        // En los visores de Procesamiento/Análisis, la imagen está dentro de un dcc.Upload:
        // no abrir el selector de archivos al ampliar.
        e.preventDefault();
        e.stopPropagation();
        cerrar();
        var v = document.createElement("div");
        v.id = "visor-ampliado";
        var grande = document.createElement("img");
        grande.src = img.src;
        grande.alt = img.alt || "";
        var pie = document.createElement("div");
        pie.className = "visor-pie";
        pie.textContent = (img.alt ? img.alt + " · " : "") + "Clic o Esc para cerrar";
        v.appendChild(grande);
        v.appendChild(pie);
        document.body.appendChild(v);
    }, true);

    document.addEventListener("keydown", function (e) {
        if (e.key === "Escape") { cerrar(); }
    });
})();
