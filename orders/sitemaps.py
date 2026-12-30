"""Public sitemap entries for the AUREN site and its working demos."""

from django.contrib.sitemaps import Sitemap
from django.urls import reverse

from .models import Project


class StaticViewSitemap(Sitemap):
    priority = 0.8
    changefreq = "monthly"

    def items(self):
        return ["home", "project_list", "privacy_policy", "terms_of_service"]

    def location(self, item):
        return reverse(item)


class DemoViewSitemap(Sitemap):
    """The three demos are real, indexable websites, not screenshots."""

    priority = 0.7
    changefreq = "monthly"

    def items(self):
        return [
            "luxora:home",
            "luxora:shop",
            "bella:home",
            "bella:menu",
            "grandpalace:home",
            "grandpalace:rooms",
        ]

    def location(self, item):
        return reverse(item)


class ProjectSitemap(Sitemap):
    priority = 0.9
    changefreq = "monthly"

    def items(self):
        return Project.objects.filter(is_published=True)

    def lastmod(self, obj):
        return obj.updated_at
