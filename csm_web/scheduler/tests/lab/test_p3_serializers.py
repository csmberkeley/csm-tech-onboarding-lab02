"""Problem 3: SectionSerializer. Run with: python3 grader -q 3"""

from scheduler.serializers import SectionSerializer


def test_serializes_exactly_the_expected_fields(section):
    assert set(SectionSerializer(section).data) == {
        "id",
        "spacetimes",
        "mentor",
        "capacity",
        "description",
        "course",
        "num_students_enrolled",
    }


def test_course_is_the_course_name(section):
    assert SectionSerializer(section).data["course"] == "CS61A"


def test_description(section):
    section.description = "Online section"
    section.save()
    assert SectionSerializer(section).data["description"] == "Online section"


def test_num_students_enrolled_only_counts_active(section, make_user, enroll):
    enroll(make_user(), section)
    enroll(make_user(), section, active=False)
    assert SectionSerializer(section).data["num_students_enrolled"] == 1


def test_json_is_camel_case(section, user, client_for):
    """The API's JSON uses camelCase, even though the serializer uses snake_case."""
    response = client_for(user).get(f"/api/sections/{section.pk}/")
    assert response.status_code == 200
    assert response.json()["numStudentsEnrolled"] == 0
    assert response.json()["mentor"]["name"] == "Ada Lovelace"
