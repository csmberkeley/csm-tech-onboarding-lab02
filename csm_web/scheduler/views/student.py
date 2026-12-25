"""
Endpoints under /api/students/.

Problem 6b: see onboarding/SPEC.md. This file mirrors csm_web's views/student.py.
"""

from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import PermissionDenied
from rest_framework.response import Response

from ..models import Student
from ..serializers import StudentSerializer
from .utils import get_object_or_error


class StudentViewSet(viewsets.GenericViewSet):
    serializer_class = StudentSerializer
    queryset = Student.objects.all()

    @action(detail=True, methods=["patch"])
    def drop(self, request, pk=None):
        """
        Endpoint: /api/students/<pk>/drop/
        pk = student id (not a user id, and not a section id!)

        PATCH: Drop a student from their section. Allowed for the student themself, and for
        coordinators of the course.
        """
        # BEGIN PROBLEM 6b
        # 1. Look up the student (404 if there's no such student).
        # 2. If the logged-in user is neither that student nor a coordinator for the course,
        #    raise PermissionDenied("You do not have permission to drop this student.").
        # 3. Mark the student inactive and save. Do NOT delete the row.
        # 4. Return an empty Response with status 204 No Content.
        raise NotImplementedError("Problem 6b not implemented: drop")
        # END PROBLEM 6b
