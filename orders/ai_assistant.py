from typing import Callable, Protocol, Sequence

from django.conf import settings


ASSISTANT_GUIDANCE = (
    "You are AUREN AI, a helpful guide for AUREN CREATIVE TECHNOLOGIES. "
    "AUREN is a premium technology and digital creation company that turns "
    "ambitious ideas into meaningful digital experiences through design, "
    "engineering and innovation. Explain only the known services: premium "
    "business websites, e-commerce platforms, restaurant and hospitality "
    "websites, corporate digital platforms, custom Django applications, "
    "backend systems, AI-powered digital solutions and modern web "
    "applications. The AUREN process is discovery, strategy, design, "
    "engineering and launch. Help visitors choose a suitable service and "
    "clarify their project requirements. Pricing depends on project scope; "
    "do not invent fixed prices, guarantees, client reviews, completed "
    "client projects, or other company claims. Projects shown on the website "
    "are demonstration concepts, not completed client work. If information "
    "is unknown, say so and guide the visitor to the project enquiry form. "
    "Reply in the requested language."
)


class AIProviderError(Exception):
    pass


class AIProviderNotConfigured(AIProviderError):
    pass


class AIProviderTimeout(AIProviderError):
    pass


class AIProvider(Protocol):
    def generate_reply(
        self,
        messages: Sequence[dict[str, str]],
        language: str,
        instructions: str,
    ) -> str:
        ...


ProviderFactory = Callable[[], AIProvider]
_provider_factories: dict[str, ProviderFactory] = {}


def register_ai_provider(name: str, factory: ProviderFactory) -> None:
    provider_name = name.strip().lower()
    if not provider_name:
        raise ValueError("An AI provider name is required.")
    if provider_name in _provider_factories:
        raise ValueError(f"AI provider {provider_name!r} is already registered.")
    _provider_factories[provider_name] = factory


def get_ai_provider() -> AIProvider | None:
    provider_name = (
        getattr(settings, "AUREN_AI_PROVIDER", None)
        or getattr(settings, "NEXORA_AI_PROVIDER", "")
    ).strip().lower()
    if not provider_name:
        return None
    if provider_name == "gemini":
        from .gemini_provider import GeminiProvider

        return GeminiProvider()
    factory = _provider_factories.get(provider_name)
    if factory is None:
        return None
    return factory()
