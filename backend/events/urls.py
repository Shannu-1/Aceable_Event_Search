from django.urls import path
from .views import health, upload, search, stats

urlpatterns = [
    path("health/", health),
    path("events/upload/", upload),
    path("events/search/", search),
    path("events/stats/", stats),
]
