"""Helpers shared by the views. The first two are copied from csm_web."""

from typing import Any

from django.core.exceptions import ObjectDoesNotExist, PermissionDenied
from django.shortcuts import get_object_or_404
from rest_framework import mixins, viewsets

from ..serializers import SectionSerializer


def get_object_or_error(specific_queryset, **kwargs):
    """
    Look up an object by kwargs in specific_queryset. If it exists there,
    return it. If the object exists but is not within the scope of the specific_queryset,
    raise a permission error (403), otherwise if the object does not exist at all raise a 404.
    """
    try:
        return specific_queryset.get(**kwargs)
    except ObjectDoesNotExist as error:
        if get_object_or_404(specific_queryset.model.objects, **kwargs):
            raise PermissionDenied() from error
        raise ObjectDoesNotExist() from error


METHOD_MIXINS = {
    "list": mixins.ListModelMixin,
    "create": mixins.CreateModelMixin,
    "retrieve": mixins.RetrieveModelMixin,
    "update": mixins.UpdateModelMixin,
    "partial_update": mixins.UpdateModelMixin,
    "destroy": mixins.DestroyModelMixin,
}


def viewset_with(*permitted_methods: str) -> Any:
    """Helper method to create a list of permitted methods for a viewset."""
    assert all(
        method in METHOD_MIXINS for method in permitted_methods
    ), "Unrecognized method for ViewSet"
    return list({
        mixin_class
        for method, mixin_class in METHOD_MIXINS.items()
        if method in permitted_methods
    }) + [viewsets.GenericViewSet]


def group_sections_by_day(sections):
    """
    Serialize sections and group them by the days they meet, in order through the week:

        {"Monday": [...], "Tuesday/Thursday": [...]}

    (csm_web does this grouping inside the database, with a Postgres-only feature.)
    """
    decorated = []
    for section in sections:
        spacetimes = sorted(
            section.spacetimes.all(), key=lambda s: (s.day_number(), s.start_time)
        )
        # dict.fromkeys removes duplicate days but keeps their order
        day_key = "/".join(dict.fromkeys(s.day_of_week for s in spacetimes))
        sort_key = [(s.day_number(), s.start_time) for s in spacetimes]
        decorated.append((sort_key, section.pk, day_key, section))

    groups = {}
    for _, _, day_key, section in sorted(decorated, key=lambda entry: entry[:2]):
        groups.setdefault(day_key, []).append(SectionSerializer(section).data)
    return groups
