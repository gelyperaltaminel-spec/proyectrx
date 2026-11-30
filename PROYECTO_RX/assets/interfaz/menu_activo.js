// Resalta en el menú lateral la sección en la que se encuentra el estudiante.
(function () {
    var ultimo = null;
    function marcar() {
        var ruta = window.location.pathname;
        if (ruta === ultimo) { return; }
        ultimo = ruta;
        document.querySelectorAll("a .menu-item").forEach(function (el) {
            var a = el.closest("a");
            var href = a ? a.getAttribute("href") : null;
            el.classList.toggle("activo", href === ruta);
        });
    }
    setInterval(marcar, 400);
})();
