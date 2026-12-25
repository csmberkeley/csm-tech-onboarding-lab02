"""
Database tables. Each class is a table, each field is a column, and each instance is a row.

Problems 1 and 2: see onboarding/SPEC.md. These are trimmed-down versions of csm_web's models.
"""

import datetime

from django.contrib.auth.models import AbstractUser
from django.core.exceptions import ValidationError
from django.db import models
from django.utils import timezone


class User(AbstractUser):
    """
    Anyone who can log in. Django's AbstractUser provides username, email, password, etc.

    A user's role isn't stored here: the same person can be a student in one course and a
    mentor in another. Roles are "profiles" (Student, Mentor, Coordinator) further down.
    """

    def can_enroll_in_course(self, course):
        """
        Determine whether this user is allowed to enroll in the given course.

        True only if the course is open for enrollment, AND the user isn't already an *active*
        student in the course, AND the user isn't a mentor for the course.
        """
        # BEGIN PROBLEM 2c
        # Django gives every User the reverse accessors `self.student_set` and
        # `self.mentor_set`. Filter them, then use .exists().
        raise NotImplementedError("Problem 2c not implemented: can_enroll_in_course")
        # END PROBLEM 2c


class ValidatingModel(models.Model):
    """
    By default, Django models do not validate on save! This abstract class (from csm_web)
    fixes that. "Abstract" means it has no table of its own; other models inherit from it.
    """

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)

    class Meta:
        abstract = True


class Course(ValidatingModel):
    name = models.SlugField(max_length=16)
    title = models.CharField(max_length=100)
    enrollment_start = models.DateTimeField()
    enrollment_end = models.DateTimeField()
    valid_until = models.DateField(help_text="The course is hidden after this date.")

    def __str__(self):
        return self.name

    def clean(self):
        super().clean()
        if self.enrollment_end <= self.enrollment_start:
            raise ValidationError("enrollment_end must be after enrollment_start")

    def is_open(self):
        """Determine whether "now" is strictly between enrollment_start and enrollment_end."""
        # BEGIN PROBLEM 2a
        # Use timezone.now(), Django's timezone-aware clock. Never datetime.datetime.now()!
        raise NotImplementedError("Problem 2a not implemented: Course.is_open")
        # END PROBLEM 2a

    def is_coordinator(self, user):
        """
        Determine whether the user is a coordinator for this course.

        EXAMPLE: this one is complete. `coordinator_set` is a reverse accessor: Coordinator has
        a foreign key to Course, so Django lets us go backwards, from a course to its coordinators.
        """
        return self.coordinator_set.filter(user=user).exists()


class Profile(ValidatingModel):
    """Links a User to a Course. Students, mentors, and coordinators are all profiles."""

    user = models.ForeignKey(User, on_delete=models.CASCADE)
    course = models.ForeignKey(Course, on_delete=models.CASCADE)

    @property
    def name(self):
        """Retrieve the user's full name."""
        return self.user.get_full_name()

    def __str__(self):
        return f"{self.name} ({self.course.name})"

    class Meta:
        abstract = True


class Coordinator(Profile):
    """Someone who runs a course. Coordinators can edit sections and drop students."""

    class Meta:
        unique_together = ("user", "course")


class Mentor(Profile):
    """Someone who teaches a section. A mentor with two sections has two Mentor profiles."""


class Section(ValidatingModel):
    """
    A small weekly class. There's no `course` field here: a section's course is its mentor's
    course, `section.mentor.course`.
    """

    capacity = models.PositiveSmallIntegerField()
    mentor = models.OneToOneField(Mentor, on_delete=models.CASCADE)
    # BEGIN PROBLEM 1
    # Add a `description` field, then make and run a migration (see the spec).
    # END PROBLEM 1

    @property
    def current_student_count(self):
        """The number of *active* students in this section."""
        # BEGIN PROBLEM 2b
        # Student.section has related_name="students", so the reverse accessor is
        # `self.students`. Let the database do the counting: .count(), not len().
        raise NotImplementedError("Problem 2b not implemented: current_student_count")
        # END PROBLEM 2b

    def __str__(self):
        return f"{self.mentor.course.name} section ({self.mentor.name})"


class Student(Profile):
    """
    One user's enrollment in one section.

    We never delete a Student when they drop: we set active=False, to keep the history.
    So almost every query about students needs to filter on active=True.
    """

    section = models.ForeignKey(
        Section, on_delete=models.CASCADE, related_name="students"
    )
    active = models.BooleanField(
        default=True, help_text="An inactive student is a dropped student."
    )

    class Meta:
        # at most ONE row per user per section, whether it's active or not
        unique_together = ("user", "section")


class Spacetime(ValidatingModel):
    """When and where a section meets. A section can have several."""

    class DayOfWeek(models.TextChoices):
        MONDAY = "Monday"
        TUESDAY = "Tuesday"
        WEDNESDAY = "Wednesday"
        THURSDAY = "Thursday"
        FRIDAY = "Friday"
        SATURDAY = "Saturday"
        SUNDAY = "Sunday"

    section = models.ForeignKey(
        Section, on_delete=models.CASCADE, related_name="spacetimes"
    )
    location = models.CharField(max_length=200)
    day_of_week = models.CharField(max_length=9, choices=DayOfWeek.choices)
    start_time = models.TimeField()
    duration = models.DurationField(default=datetime.timedelta(hours=1))

    def day_number(self):
        """Day of the week as a number, in ISO format: Monday = 1, ..., Sunday = 7."""
        return self.DayOfWeek.values.index(self.day_of_week) + 1

    def __str__(self):
        return f"{self.day_of_week} {self.start_time:%I:%M %p}, {self.location}"
