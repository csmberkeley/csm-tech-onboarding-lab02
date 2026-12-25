"""Problem 6: enrolling and dropping. Run with: python3 grader -q 6"""

import pytest
from scheduler.models import Coordinator, Mentor, Student

CANNOT_ENROLL = "You cannot enroll in this course."
SECTION_FULL = "There is no space available in this section."

# ----- 6a: PUT /api/sections/<id>/students/ -----


def put_enroll(client, section):
    """Send the request that enrolls the logged-in user."""
    return client.put(f"/api/sections/{section.pk}/students/")


def test_enroll(user, client_for, course, section):
    response = put_enroll(client_for(user), section)
    assert response.status_code == 201
    student = Student.objects.get(user=user)
    assert (student.section, student.course, student.active) == (section, course, True)
    assert response.json() == {"id": student.pk}


def test_enroll_in_full_section(user, client_for, section, make_user, enroll):
    enroll(make_user(), section)
    enroll(make_user(), section)
    response = put_enroll(client_for(user), section)
    assert response.status_code == 403
    assert response.json()["detail"] == SECTION_FULL
    assert not Student.objects.filter(user=user).exists()


def test_dropped_students_free_up_their_seat(
    user, client_for, section, make_user, enroll
):
    enroll(make_user(), section)
    enroll(make_user(), section, active=False)
    assert put_enroll(client_for(user), section).status_code == 201


def test_enroll_when_course_is_closed(user, client_for, make_course, make_section):
    section = make_section(make_course(start=1, end=2))
    response = put_enroll(client_for(user), section)
    assert response.status_code == 403
    assert response.json()["detail"] == CANNOT_ENROLL


def test_enroll_in_second_section_of_course(
    user, client_for, course, section, make_section, enroll
):
    enroll(user, make_section(course))
    response = put_enroll(client_for(user), section)
    assert response.status_code == 403
    assert response.json()["detail"] == CANNOT_ENROLL
    assert Student.objects.filter(user=user).count() == 1


def test_checks_run_in_order(user, client_for, course, make_section):
    """A mentor enrolling in a full section of their own course gets the course error."""
    Mentor.objects.create(user=user, course=course)
    response = put_enroll(client_for(user), make_section(course, capacity=0))
    assert response.status_code == 403
    assert response.json()["detail"] == CANNOT_ENROLL


def test_reenroll_reuses_the_old_row(user, client_for, section, enroll):
    dropped = enroll(user, section, active=False)
    response = put_enroll(client_for(user), section)
    assert response.status_code == 201
    assert response.json() == {"id": dropped.pk}
    assert Student.objects.get(user=user).active is True


# ----- 6b: PATCH /api/students/<id>/drop/ -----


def patch_drop(client, student):
    """Send the request that drops a student."""
    return client.patch(f"/api/students/{student.pk}/drop/")


@pytest.fixture
def student(section, make_user, enroll):
    """An active student in the section."""
    return enroll(make_user(), section)


def test_student_can_drop_themself(client_for, student):
    assert patch_drop(client_for(student.user), student).status_code == 204
    # the row must still exist, but be inactive
    student.refresh_from_db()
    assert student.active is False


def test_coordinator_can_drop_a_student(user, client_for, course, student):
    Coordinator.objects.create(user=user, course=course)
    assert patch_drop(client_for(user), student).status_code == 204
    student.refresh_from_db()
    assert student.active is False


def test_others_cannot_drop_a_student(user, client_for, student, make_course):
    Coordinator.objects.create(user=user, course=make_course("CS61B"))
    response = patch_drop(client_for(user), student)
    assert response.status_code == 403
    assert (
        response.json()["detail"] == "You do not have permission to drop this student."
    )
    student.refresh_from_db()
    assert student.active is True


def test_drop_missing_student_is_404(user, client_for):
    assert client_for(user).patch("/api/students/999/drop/").status_code == 404
