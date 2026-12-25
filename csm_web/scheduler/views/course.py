"""
Endpoints under /api/courses/.

Problem 4: see onboarding/SPEC.md. This file mirrors csm_web's views/course.py.
"""

from django.utils import timezone
from rest_framework.decorators import action
from rest_framework.response import Response

from ..models import Course, Section
from ..serializers import CourseSerializer
from .utils import get_object_or_error, group_sections_by_day, viewset_with


class CourseViewSet(*viewset_with("list", "retrieve")):
    """
    GET /api/courses/ and GET /api/courses/<pk>/ come for free from `viewset_with`. They
    serialize whatever get_queryset() returns, using serializer_class.
    """

    serializer_class = CourseSerializer

    def get_queryset(self):
        """
        Fetch the courses to show, sorted by name.

        Excludes courses that are past their `valid_until` date.
        """
        # BEGIN PROBLEM 4a
        # `timezone.localdate()` is today's date. A course is still valid ON its valid_until
        # date (hint: the `__gte` lookup).
        raise NotImplementedError("Problem 4a not implemented: get_queryset")
        # END PROBLEM 4a

    @action(detail=True)
    def sections(self, request, pk=None):
        """
        Endpoint: /api/courses/<pk>/sections/
        pk = course id

        GET: Get the course's sections grouped by day, along with whether the user is a
        coordinator for the course.
        """
        # BEGIN PROBLEM 4b
        # 1. Look up the course with get_object_or_error, searching self.get_queryset().
        # 2. Query for the sections in that course. Section has no `course` field, so the
        #    lookup has to go through the mentor.
        # 3. Return a Response containing a dict with two keys, "userIsCoordinator" and
        #    "sections". Use course.is_coordinator and group_sections_by_day.
        raise NotImplementedError("Problem 4b not implemented: sections")
        # END PROBLEM 4b
