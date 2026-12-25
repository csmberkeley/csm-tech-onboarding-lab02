"""Problem 2: model methods. Run with: python3 grader -q 2"""

from scheduler.models import Mentor

# ----- 2a: Course.is_open -----


def test_is_open_during_enrollment(make_course):
    assert make_course(start=-1, end=1).is_open() is True


def test_is_open_before_enrollment_starts(make_course):
    assert make_course(start=1, end=2).is_open() is False


def test_is_open_after_enrollment_ends(make_course):
    assert make_course(start=-2, end=-1).is_open() is False


# ----- 2b: Section.current_student_count -----


def test_count_empty_section(section):
    assert section.current_student_count == 0


def test_count_ignores_dropped_students(section, make_user, enroll):
    enroll(make_user(), section)
    enroll(make_user(), section)
    enroll(make_user(), section, active=False)
    assert section.current_student_count == 2


def test_count_ignores_other_sections(section, course, make_section, make_user, enroll):
    enroll(make_user(), make_section(course))
    assert section.current_student_count == 0


# ----- 2c: User.can_enroll_in_course -----


def test_can_enroll_in_open_course(user, course):
    assert user.can_enroll_in_course(course) is True


def test_cannot_enroll_in_closed_course(user, make_course):
    assert user.can_enroll_in_course(make_course(start=1, end=2)) is False


def test_cannot_enroll_twice_in_the_same_course(user, course, section, enroll):
    enroll(user, section)
    assert user.can_enroll_in_course(course) is False


def test_can_enroll_again_after_dropping(user, course, section, enroll):
    enroll(user, section, active=False)
    assert user.can_enroll_in_course(course) is True


def test_mentor_cannot_enroll_in_their_own_course(user, course):
    Mentor.objects.create(user=user, course=course)
    assert user.can_enroll_in_course(course) is False


def test_profiles_in_other_courses_dont_matter(
    user, course, make_course, make_section, enroll
):
    enroll(user, make_section(make_course("CS61B")))
    Mentor.objects.create(user=user, course=make_course("CS70"))
    assert user.can_enroll_in_course(course) is True
