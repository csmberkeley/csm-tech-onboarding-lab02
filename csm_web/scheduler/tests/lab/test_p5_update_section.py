"""Problem 5: PATCH /api/sections/<id>/. Run with: python3 grader -q 5"""

import pytest
from scheduler.models import Coordinator


@pytest.fixture
def coordinator(course, make_user):
    """A coordinator for the course."""
    return Coordinator.objects.create(user=make_user(), course=course).user


def patch(client, section, body):
    """Send a PATCH request with a JSON body."""
    return client.patch(f"/api/sections/{section.pk}/", body, format="json")


def test_coordinator_can_edit(coordinator, client_for, section):
    response = patch(
        client_for(coordinator), section, {"description": "EOP", "capacity": 6}
    )
    assert response.status_code == 200
    section.refresh_from_db()
    assert section.description == "EOP"
    assert section.capacity == 6


def test_returns_the_whole_updated_section(coordinator, client_for, section):
    response = patch(client_for(coordinator), section, {"description": "EOP"})
    assert response.status_code == 200
    data = response.json()
    assert data["description"] == "EOP"
    assert data["id"] == section.pk
    assert data["course"] == "CS61A"
    assert data["numStudentsEnrolled"] == 0


def test_fields_left_out_are_unchanged(coordinator, client_for, section):
    section.description = "Keep me"
    section.save()
    response = patch(client_for(coordinator), section, {"capacity": 9})
    assert response.status_code == 200
    section.refresh_from_db()
    assert (section.capacity, section.description) == (9, "Keep me")


@pytest.mark.parametrize("body", [{"description": "x" * 101}, {"capacity": -1}])
def test_invalid_body_is_400(coordinator, client_for, section, body):
    assert patch(client_for(coordinator), section, body).status_code == 400
    section.refresh_from_db()
    assert (section.capacity, section.description) == (2, "")


def test_other_users_get_403(user, client_for, section, make_course):
    # being a coordinator for some OTHER course doesn't count
    Coordinator.objects.create(user=user, course=make_course("CS61B"))
    for someone in (user, section.mentor.user):
        response = patch(client_for(someone), section, {"description": "hacked"})
        assert response.status_code == 403
        assert response.json()["detail"] == "Only coordinators can edit a section."
    section.refresh_from_db()
    assert section.description == ""


def test_missing_section_is_404(coordinator, client_for):
    response = client_for(coordinator).patch("/api/sections/999/", {}, format="json")
    assert response.status_code == 404
