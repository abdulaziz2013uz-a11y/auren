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

    var mainImage = document.querySelector("[data-gallery-main]");
    if (mainImage) {
        document.querySelectorAll("[data-gallery-thumb]").forEach(function (thumb) {
            thumb.addEventListener("click", function () {
                document.querySelectorAll("[data-gallery-thumb]").forEach(function (other) {
                    other.classList.remove("is-active");
                });
                thumb.classList.add("is-active");
                mainImage.src = thumb.dataset.src;
            });
        });
    }

    document.querySelectorAll("[data-auto-submit]").forEach(function (select) {
        select.addEventListener("change", function () {
            if (select.form) select.form.submit();
        });
    });

    // Keep check-out after check-in on any date pair on the page.
    document.querySelectorAll("form").forEach(function (form) {
        var checkIn = form.querySelector('input[name="check_in"]');
        var checkOut = form.querySelector('input[name="check_out"]');
        if (!checkIn || !checkOut) return;
        function sync() {
            if (!checkIn.value) return;
            var arrival = new Date(checkIn.value);
            arrival.setDate(arrival.getDate() + 1);
            var iso = arrival.toISOString().slice(0, 10);
            checkOut.min = iso;
            if (checkOut.value && checkOut.value < iso) {
                checkOut.value = iso;
            }
        }
        checkIn.addEventListener("change", sync);
        sync();
    });
})();
