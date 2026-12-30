from django.conf import settings


def auren_site(request):
    """Expose shared AUREN CREATIVE TECHNOLOGIES contact details to templates."""

    socials = [
        ("Telegram", getattr(settings, "AUREN_TELEGRAM_URL", "")),
        ("GitHub", getattr(settings, "AUREN_GITHUB_URL", "")),
        ("LinkedIn", getattr(settings, "AUREN_LINKEDIN_URL", "")),
        ("Instagram", getattr(settings, "AUREN_INSTAGRAM_URL", "")),
    ]
    phone = getattr(settings, "AUREN_CONTACT_PHONE", "")
    phone_tel = getattr(
        settings,
        "AUREN_CONTACT_PHONE_TEL",
        "",
    ) or "".join(character for character in phone if character.isdigit())
    if phone_tel and not phone_tel.startswith("+"):
        phone_tel = f"+{phone_tel}"

    site = {
        "brand": "AUREN",
        "brand_full": "AUREN CREATIVE TECHNOLOGIES",
        "tagline": "WE SHAPE WHAT'S NEXT.",
        "email": getattr(
            settings,
            "AUREN_CONTACT_EMAIL",
            "abdulaziz2013.uz@gmail.com",
        ),
        "phone": phone,
        "phone_tel": phone_tel,
        "location": getattr(settings, "AUREN_LOCATION", "Uzbekistan"),
        "telegram_url": getattr(settings, "AUREN_TELEGRAM_URL", ""),
        "socials": [
            {"label": label, "url": url}
            for label, url in socials
            if url
        ],
    }
    # "nexora" is kept as an alias so older demo templates keep working.
    return {"auren": site, "nexora": site}


# Context processor path referenced by settings.py
nexora_site = auren_site
