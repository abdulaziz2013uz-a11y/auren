(function () {
    "use strict";

    document.querySelectorAll("[data-dismiss]").forEach(function (button) {
        button.addEventListener("click", function () {
            var message = button.closest(".message");
            if (message) {
                message.remove();
            }
        });
    });

    var navToggle = document.querySelector("[data-nav-toggle]");
    var mobileNav = document.getElementById("mobileNav");
    if (navToggle && mobileNav) {
        navToggle.addEventListener("click", function () {
            var open = navToggle.getAttribute("aria-expanded") === "true";
            navToggle.setAttribute("aria-expanded", String(!open));
            navToggle.setAttribute("aria-label", open ? "Open menu" : "Close menu");
            mobileNav.hidden = open;
        });
    }

    var main = document.querySelector("[data-gallery-main] img");
    if (main) {
        document.querySelectorAll("[data-gallery-thumb]").forEach(function (thumb) {
            thumb.addEventListener("click", function () {
                document.querySelectorAll("[data-gallery-thumb]").forEach(function (other) {
                    other.classList.remove("is-active");
                });
                thumb.classList.add("is-active");
                main.src = thumb.dataset.src;
                main.alt = thumb.dataset.alt || "";
            });
        });
    }

    document.querySelectorAll("[data-auto-submit]").forEach(function (select) {
        select.addEventListener("change", function () {
            if (select.form) {
                select.form.submit();
            }
        });
    });
})();
