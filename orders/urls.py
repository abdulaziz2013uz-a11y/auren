from django.urls import path
from . import views
from . import ai_views

urlpatterns = [
    path("", views.home, name="home"),
    path("projects/", views.project_list, name="project_list"),
    path("projects/<slug:slug>/", views.project_detail, name="project_detail"),
    path("privacy/", views.privacy_policy, name="privacy_policy"),
    path("terms/", views.terms_of_service, name="terms_of_service"),
    path("api/orders/", views.create_order, name="create_order"),
    path("api/assistant/", ai_views.assistant_reply, name="assistant_reply"),
]
