"""
Endpoints under /api/sections/.

Problems 5 and 6a: see onboarding/SPEC.md. This file mirrors csm_web's views/section.py.
"""

from django.db import transaction
from rest_framework import status
from rest_framework.decorators import action
from rest_framework.exceptions import PermissionDenied
from rest_framework.response import Response

from ..models import Section, Student
from ..serializers import SectionSerializer, SectionUpdateSerializer
from .utils import get_object_or_error, viewset_with


class SectionViewSet(*viewset_with("retrieve")):
    """GET /api/sections/<pk>/ comes for free from `viewset_with`."""

    serializer_class = SectionSerializer
    queryset = Section.objects.all()

    def partial_update(self, request, pk=None):
        """
        Endpoint: /api/sections/<pk>/
        pk = section id

        PATCH: Update a section's capacity and/or description. Coordinators only.
        """
        section = get_object_or_error(self.get_queryset(), pk=pk)
        # BEGIN PROBLEM 5
        # 1. If the user isn't a coordinator for the section's course, raise PermissionDenied
        #    with the message "Only coordinators can edit a section."
        # 2. Validate request.data with SectionUpdateSerializer, then save it. An invalid
        #    body should give a 400. (See "Writing with a serializer" in the spec.)
        # 3. Return the whole updated section, serialized with SectionSerializer.
        raise NotImplementedError("Problem 5 not implemented: partial_update")
        # END PROBLEM 5

    @action(detail=True, methods=["put"])
    def students(self, request, pk=None):
        """
        Endpoint: /api/sections/<pk>/students/
        pk = section id

        PUT: Enroll the logged-in user in this section.
        """
        get_object_or_error(self.get_queryset(), pk=pk)
        # Two students could go for the last seat at the same moment. Everything in this block
        # is one transaction, and select_for_update() makes the second request wait until the
        # first has finished. This is done for you; you'll write it yourself in Project 1.
        # (SQLite has no row locks, so Django skips the select_for_update here.)
        with transaction.atomic():
            section = Section.objects.select_for_update().get(pk=pk)
            # BEGIN PROBLEM 6a
            # Check these in order. Each failure raises PermissionDenied with the message:
            #   1. the user can't enroll in the course (Problem 2c)
            #                              -> "You cannot enroll in this course."
            #   2. the section is full     -> "There is no space available in this section."
            # Then enroll them. Careful: if they dropped this section before, they already have
            # an inactive Student row, and unique_together forbids a second one.
            # Return {"id": <the student's id>} with status 201 Created.
            raise NotImplementedError("Problem 6a not implemented: students")
            # END PROBLEM 6a
