/*
 * Botón de información «?»:
 * cierra el globo al hacer clic fuera de él o al pulsar Escape.
 * Lo hace "clicando" el propio botón, para que Dash actualice su estado.
 */
(function () {
    function abiertos() {
        return document.querySelectorAll(".rx-info-wrap.abierto");
    }

    function cerrar(wrap) {
        var boton = wrap.querySelector(".rx-info-btn");
        if (boton) {
            boton.click();
        }
    }

    document.addEventListener("click", function (evento) {
        abiertos().forEach(function (wrap) {
            var t = evento.target;
            // No cerrar si se está cambiando el método o el filtro: así la ficha
            // se actualiza a la vista mientras el globo sigue abierto.
            var enSelector = t.closest && t.closest(
                "#rx-metodo, #rx-filtro, [role='listbox'], [role='option'], " +
                ".Select-menu-outer, .dash-dropdown-options"
            );
            if (!wrap.contains(t) && !enSelector) {
                cerrar(wrap);
            }
        });
    });

    document.addEventListener("keydown", function (evento) {
        if (evento.key === "Escape") {
            abiertos().forEach(cerrar);
        }
    });
})();
