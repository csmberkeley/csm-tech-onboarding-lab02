"""
Fixtures shared by the lab's tests.

A test that takes an argument called `section` gets whatever the fixture named "section"
returns. Each test runs against a fresh, empty database.
"""

from datetime import time, timedelta
from itertools import count

import pytest
from django.utils import timezone
from rest_framework.test import APIClient
from scheduler.models import Course, Mentor, Section, Spacetime, Student, User

_numbers = count(1)


@pytest.fixture(autouse=True)
def _use_database(db):  # pylint: disable=unused-argument
    """Give every test access to the test database."""


@pytest.fixture
def make_user():
    """make_user() creates a new user."""

    def make(first_name="Oski", last_name="Bear"):
        username = f"user{next(_numbers)}"
        return User.objects.create(
            username=username,
            email=f"{username}@example.com",
            first_name=first_name,
            last_name=last_name,
        )

    return make


@pytest.fixture
def make_course():
    """make_course(start=-7, end=7, valid=60) creates a course; dates are in days from now."""

    def make(name="CS61A", start=-7, end=7, valid=60):
        now = timezone.now()
        return Course.objects.create(
            name=name,
            title=f"{name} title",
            enrollment_start=now + timedelta(days=start),
            enrollment_end=now + timedelta(days=end),
            valid_until=timezone.localdate() + timedelta(days=valid),
        )

    return make


@pytest.fixture
def make_section(make_user):
    """make_section(course, capacity=2, days=("Monday",)) creates a section and its mentor."""

    def make(course, capacity=2, days=("Monday",), hour=10):
        mentor = Mentor.objects.create(user=make_user("Ada", "Lovelace"), course=course)
        section = Section.objects.create(mentor=mentor, capacity=capacity)
        for day in days:
            Spacetime.objects.create(
                section=section, day_of_week=day, start_time=time(hour), location="Soda"
            )
        return section

    return make


@pytest.fixture
def enroll():
    """enroll(user, section) creates a Student directly, without using the API."""

    def make(user, section, active=True):
        return Student.objects.create(
            user=user, section=section, course=section.mentor.course, active=active
        )

    return make


@pytest.fixture
def course(make_course):
    """An open course."""
    return make_course()


@pytest.fixture
def section(course, make_section):
    """An empty section with 2 seats, in an open course."""
    return make_section(course)


@pytest.fixture
def user(make_user):
    """A user with no profiles."""
    return make_user()


@pytest.fixture
def client_for():
    """client_for(user) is an API client that's logged in as that user."""

    def make(user):
        client = APIClient()
        client.force_authenticate(user)
        return client

    return make
