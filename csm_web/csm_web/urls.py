from django.contrib import admin
from django.urls import include, path
from django.views.generic import RedirectView

urlpatterns = [
    path("", RedirectView.as_view(url="/api/")),
    path("admin/", admin.site.urls),
    # everything under /api/ is defined in scheduler/urls.py
    path("api/", include("scheduler.urls")),
    # the "Log in" link on the browsable API pages
    path("api-auth/", include("rest_framework.urls")),
]
