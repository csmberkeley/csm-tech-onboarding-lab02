"""Problem 4: course endpoints. Run with: python3 grader -q 4"""

from scheduler.models import Coordinator

# ----- 4a: get_queryset -----


def test_list_is_sorted_by_name(user, client_for, make_course):
    for name in ("CS70", "CS61A", "CS61B"):
        make_course(name)
    response = client_for(user).get("/api/courses/")
    assert response.status_code == 200
    assert [course["name"] for course in response.json()] == ["CS61A", "CS61B", "CS70"]


def test_list_hides_courses_that_are_over(user, client_for, make_course):
    make_course("OVER", start=-100, end=-50, valid=-1)
    make_course("LASTDAY", start=-100, end=-50, valid=0)
    # a course that isn't open for enrollment yet should still be listed
    make_course("SOON", start=10, end=20)
    response = client_for(user).get("/api/courses/")
    assert [course["name"] for course in response.json()] == ["LASTDAY", "SOON"]


# ----- 4b: sections -----


def test_sections_grouped_by_day(user, client_for, course, make_section):
    tue_thu = make_section(course, days=("Tuesday", "Thursday"))
    monday_late = make_section(course, days=("Monday",), hour=15)
    monday_early = make_section(course, days=("Monday",), hour=9)

    response = client_for(user).get(f"/api/courses/{course.pk}/sections/")
    assert response.status_code == 200
    sections = response.json()["sections"]
    ids = {day: [s["id"] for s in group] for day, group in sections.items()}
    assert ids == {
        "Monday": [monday_early.pk, monday_late.pk],
        "Tuesday/Thursday": [tue_thu.pk],
    }


def test_sections_only_from_this_course(
    user, client_for, course, make_course, make_section
):
    make_section(make_course("CS61B"))
    response = client_for(user).get(f"/api/courses/{course.pk}/sections/")
    assert response.json() == {"userIsCoordinator": False, "sections": {}}


def test_user_is_coordinator(user, client_for, course, make_course):
    Coordinator.objects.create(user=user, course=course)
    other = make_course("CS61B")
    client = client_for(user)
    mine = client.get(f"/api/courses/{course.pk}/sections/").json()
    theirs = client.get(f"/api/courses/{other.pk}/sections/").json()
    assert mine["userIsCoordinator"] is True
    assert theirs["userIsCoordinator"] is False


def test_sections_of_missing_course_is_404(user, client_for):
    assert client_for(user).get("/api/courses/999/sections/").status_code == 404


def test_sections_of_hidden_course_is_403(user, client_for, make_course):
    """get_object_or_error: the course exists, but it isn't in get_queryset()."""
    over = make_course(start=-100, end=-50, valid=-1)
    response = client_for(user).get(f"/api/courses/{over.pk}/sections/")
    assert response.status_code == 403
