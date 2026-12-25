"""Problem 1: Section.description and its migration. Run with: python3 grader -q 1"""

import pytest
from django.core.exceptions import FieldDoesNotExist, ValidationError
from django.core.management import call_command
from django.db import models
from scheduler.models import Section


def get_description_field():
    """Get the description field, or fail with a readable message."""
    try:
        return Section._meta.get_field("description")
    except FieldDoesNotExist:
        pytest.fail("Section has no `description` field yet")


def test_field_definition():
    field = get_description_field()
    assert isinstance(field, models.CharField)
    assert field.max_length == 100
    assert field.blank is True, "description should be optional (blank=True)"
    assert field.null is False, "use an empty string for 'no description', not NULL"


def test_migration_exists():
    get_description_field()
    try:
        call_command("makemigrations", check=True, dry_run=True, verbosity=0)
    except SystemExit:
        pytest.fail("models.py doesn't match your migrations: run makemigrations")


def test_description_is_saved_and_defaults_to_empty(section):
    get_description_field()
    assert section.description == ""
    section.description = "Transfer students welcome"
    section.save()
    section.refresh_from_db()  # re-read the row from the database
    assert section.description == "Transfer students welcome"


def test_description_over_100_characters_is_rejected(section):
    get_description_field()
    section.description = "x" * 101
    with pytest.raises(ValidationError):
        section.save()
