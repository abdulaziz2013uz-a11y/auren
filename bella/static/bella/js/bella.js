(function () {
    "use strict";

    document.querySelectorAll("[data-dismiss]").forEach(function (button) {
        button.addEventListener("click", function () {
            var message = button.closest(".message");
            if (message) message.remove();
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

    document.querySelectorAll("[data-auto-submit]").forEach(function (control) {
        control.addEventListener("change", function () {
            if (control.form) control.form.submit();
        });
    });

    // Hide the address field when collecting in person.
    var service = document.querySelector('select[name="service"]');
    var address = document.querySelector('textarea[name="address"]');
    if (service && address) {
        var field = address.closest(".field");
        function syncService() {
            if (!field) return;
            var delivery = service.value === "delivery";
            field.hidden = !delivery;
            address.required = delivery;
        }
        service.addEventListener("change", syncService);
        syncService();
    }
})();
