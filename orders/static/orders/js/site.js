"use strict";

const translate = (message) => window.AurenUI ? window.AurenUI.t(message) : message;
const menuToggle = document.querySelector(".menu-toggle");
const navLinks = document.getElementById("navLinks");
const siteHeader = document.getElementById("siteHeader");

if (siteHeader) {
    const syncHeaderState = () => {
        siteHeader.classList.toggle("is-scrolled", window.scrollY > 12);
    };
    syncHeaderState();
    window.addEventListener("scroll", syncHeaderState, { passive: true });
}

// Service links, pricing cards and solution cards pre-select matching options
// in the enquiry form so the visitor does not have to repeat their choice.
function selectMatchingOption(selectId, requested) {
    const select = document.getElementById(selectId);
    if (!select || !requested) return;
    const matchingOption = Array.from(select.options)
        .find((option) => option.value === requested || option.text === requested);
    if (matchingOption) {
        select.value = matchingOption.value;
        select.removeAttribute("aria-invalid");
    }
}

document.querySelectorAll("[data-service], [data-package]").forEach((link) => {
    link.addEventListener("click", () => {
        if (link.dataset.service) selectMatchingOption("service", link.dataset.service);
        if (link.dataset.package) selectMatchingOption("package", link.dataset.package);
        if (link.dataset.budget) selectMatchingOption("budget", link.dataset.budget);
    });
});

if (menuToggle && navLinks) {
    menuToggle.addEventListener("click", () => {
        const isOpen = menuToggle.getAttribute("aria-expanded") === "true";
        menuToggle.setAttribute("aria-expanded", String(!isOpen));
        menuToggle.setAttribute("aria-label", translate(isOpen ? "Open menu" : "Close menu"));
        navLinks.classList.toggle("is-open", !isOpen);
    });

    navLinks.querySelectorAll("a").forEach((link) => {
        link.addEventListener("click", () => {
            menuToggle.setAttribute("aria-expanded", "false");
            menuToggle.setAttribute("aria-label", translate("Open menu"));
            navLinks.classList.remove("is-open");
        });
    });

    document.addEventListener("keydown", (event) => {
        if (event.key === "Escape" && menuToggle.getAttribute("aria-expanded") === "true") {
            menuToggle.setAttribute("aria-expanded", "false");
            menuToggle.setAttribute("aria-label", translate("Open menu"));
            navLinks.classList.remove("is-open");
            menuToggle.focus();
        }
    });
}

const year = document.getElementById("year");
if (year) {
    year.textContent = String(new Date().getFullYear());
}

const revealElements = document.querySelectorAll(".reveal");
if ("IntersectionObserver" in window) {
    const revealObserver = new IntersectionObserver((entries, observer) => {
        entries.forEach((entry) => {
            if (entry.isIntersecting) {
                entry.target.classList.add("is-visible");
                observer.unobserve(entry.target);
            }
        });
    }, { threshold: 0.12 });
    revealElements.forEach((element) => revealObserver.observe(element));
} else {
    revealElements.forEach((element) => element.classList.add("is-visible"));
}

const cursorGlow = document.getElementById("cursorGlow");
if (cursorGlow && window.matchMedia("(hover: hover) and (pointer: fine)").matches) {
    document.addEventListener("pointermove", (event) => {
        cursorGlow.style.left = `${event.clientX}px`;
        cursorGlow.style.top = `${event.clientY}px`;
    }, { passive: true });
}

const form = document.getElementById("contactForm");
if (form) {
    const status = document.getElementById("formStatus");
    const submitButton = form.querySelector('button[type="submit"]');
    const buttonLabel = submitButton.querySelector(".button-label");
    const requiredFields = ["name", "email", "phone", "service", "message"];
    const idempotencyStorageKey = "auren-order-idempotency-key";
    let activeIdempotencyKey = null;
    let activeIdempotencyFingerprint = null;

    function createIdempotencyKey() {
        if (window.crypto && typeof window.crypto.randomUUID === "function") {
            return window.crypto.randomUUID();
        }
        const bytes = new Uint8Array(16);
        if (window.crypto && typeof window.crypto.getRandomValues === "function") {
            window.crypto.getRandomValues(bytes);
        } else {
            bytes.forEach((value, index) => {
                bytes[index] = Math.floor(Math.random() * 256);
            });
        }
        bytes[6] = (bytes[6] & 15) | 64;
        bytes[8] = (bytes[8] & 63) | 128;
        const hex = Array.from(bytes, (value) => value.toString(16).padStart(2, "0")).join("");
        return `${hex.slice(0, 8)}-${hex.slice(8, 12)}-${hex.slice(12, 16)}-${hex.slice(16, 20)}-${hex.slice(20)}`;
    }

    function submissionFingerprint(payload) {
        return JSON.stringify([
            payload.name,
            payload.company,
            payload.email,
            payload.phone,
            payload.service,
            payload.package,
            payload.budget,
            payload.message,
            payload.requirements
        ]);
    }

    function getIdempotencyKey(payload) {
        const fingerprint = submissionFingerprint(payload);
        if (activeIdempotencyKey) {
            if (activeIdempotencyFingerprint === fingerprint) {
                return activeIdempotencyKey;
            }
            activeIdempotencyKey = createIdempotencyKey();
            activeIdempotencyFingerprint = fingerprint;
            try {
                sessionStorage.setItem(idempotencyStorageKey, activeIdempotencyKey);
            } catch (error) {
                // In-memory retries remain idempotent when session storage is unavailable.
            }
            return activeIdempotencyKey;
        }

        let savedKey = null;
        try {
            savedKey = sessionStorage.getItem(idempotencyStorageKey);
        } catch (error) {
            savedKey = null;
        }
        activeIdempotencyKey = savedKey || createIdempotencyKey();
        activeIdempotencyFingerprint = fingerprint;
        try {
            sessionStorage.setItem(idempotencyStorageKey, activeIdempotencyKey);
        } catch (error) {
            // In-memory retries remain idempotent when session storage is unavailable.
        }
        return activeIdempotencyKey;
    }

    function clearIdempotencyKey(key) {
        if (activeIdempotencyKey === key) {
            activeIdempotencyKey = null;
            activeIdempotencyFingerprint = null;
        }
        try {
            if (sessionStorage.getItem(idempotencyStorageKey) === key) {
                sessionStorage.removeItem(idempotencyStorageKey);
            }
        } catch (error) {
            // The key will be replaced on the next form submission.
        }
    }

    requiredFields.forEach((fieldName) => {
        const field = form.elements.namedItem(fieldName);
        field.addEventListener("input", () => field.removeAttribute("aria-invalid"));
        field.addEventListener("change", () => field.removeAttribute("aria-invalid"));
    });

    form.addEventListener("submit", async (event) => {
        event.preventDefault();
        status.textContent = "";
        status.className = "form-status";

        const invalidField = requiredFields
            .map((fieldName) => form.elements.namedItem(fieldName))
            .find((field) => !field.value.trim() || !field.checkValidity());

        if (invalidField) {
            invalidField.setAttribute("aria-invalid", "true");
            invalidField.focus();
            status.textContent = translate("Please check the required fields and try again.");
            status.classList.add("is-error");
            return;
        }

        const payload = {
            name: form.elements.namedItem("name").value.trim(),
            company: form.elements.namedItem("company") ? form.elements.namedItem("company").value.trim() : "",
            email: form.elements.namedItem("email").value.trim(),
            phone: form.elements.namedItem("phone").value.trim(),
            service: form.elements.namedItem("service").value.trim(),
            package: form.elements.namedItem("package") ? form.elements.namedItem("package").value.trim() : "",
            budget: form.elements.namedItem("budget") ? form.elements.namedItem("budget").value.trim() : "",
            message: form.elements.namedItem("message").value.trim(),
            requirements: form.elements.namedItem("requirements") ? form.elements.namedItem("requirements").value.trim() : "",
            language: window.AurenUI ? window.AurenUI.getLanguage() : "uz"
        };
        const idempotencyKey = getIdempotencyKey(payload);

        submitButton.disabled = true;
        document.querySelectorAll("[data-language-option]").forEach((button) => {
            button.disabled = true;
        });
        buttonLabel.textContent = translate("Sending enquiry…");
        status.textContent = translate("Sending your enquiry securely.");

        try {
            const response = await fetch("/api/orders/", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json",
                    "X-CSRFToken": form.querySelector('[name="csrfmiddlewaretoken"]').value,
                    "Idempotency-Key": idempotencyKey,
                    "Accept-Language": payload.language
                },
                body: JSON.stringify(payload)
            });

            let result;
            try {
                result = await response.json();
            } catch {
                throw new Error(translate("We couldn't read the server response. Please try again."));
            }

            if (!response.ok || !result.success) {
                if (response.status === 409 && result.error_code === "idempotency_conflict") {
                    clearIdempotencyKey(idempotencyKey);
                    throw new Error(translate("The form changed after a previous attempt. Please submit it again."));
                }
                throw new Error(translate("Your enquiry could not be sent. Please try again."));
            }

            status.textContent = result.message || translate("Thank you — your enquiry has been received.");
            status.classList.add("is-success");
            clearIdempotencyKey(idempotencyKey);
            form.reset();
            requiredFields.forEach((fieldName) => {
                form.elements.namedItem(fieldName).removeAttribute("aria-invalid");
            });
        } catch (error) {
            status.textContent = error instanceof Error
                ? error.message
                : translate("We couldn't send your enquiry. Please try again.");
            status.classList.add("is-error");
        } finally {
            submitButton.disabled = false;
            document.querySelectorAll("[data-language-option]").forEach((button) => {
                button.disabled = false;
            });
            buttonLabel.textContent = translate("Send project enquiry");
        }
    });
}
