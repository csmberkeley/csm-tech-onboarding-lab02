"""
Maps URLs to views. This file is complete.

The router turns each ViewSet into a set of URLs. For example, CourseViewSet provides:
    GET /api/courses/                 -> CourseViewSet.list      (from ListModelMixin)
    GET /api/courses/<pk>/            -> CourseViewSet.retrieve  (from RetrieveModelMixin)
    GET /api/courses/<pk>/sections/   -> CourseViewSet.sections  (because of @action)
"""

from rest_framework.routers import DefaultRouter

from . import views

router = DefaultRouter()
router.register(r"courses", views.CourseViewSet, basename="course")
router.register(r"sections", views.SectionViewSet, basename="section")
router.register(r"students", views.StudentViewSet, basename="student")

urlpatterns = router.urls
