"""
Serializers convert model instances to JSON-friendly data (and validate data coming back in).

Problem 3: see onboarding/SPEC.md. This file mirrors csm_web's serializers.py.
"""

from rest_framework import serializers

from .models import Course, Mentor, Section, Spacetime, Student


class CourseSerializer(serializers.ModelSerializer):
    """
    Serializer for Course objects.

    EXAMPLE: this one is complete. `id`, `name` and `enrollment_start` are model fields, so
    ModelSerializer handles them by itself. The other two are computed: for a
    SerializerMethodField called `foo`, DRF calls the method `get_foo(self, obj)`.
    """

    enrollment_open = serializers.SerializerMethodField()
    user_can_enroll = serializers.SerializerMethodField()

    def get_enrollment_open(self, obj):
        """Determine whether the course is open for enrollment"""
        return obj.is_open()

    def get_user_can_enroll(self, obj):
        """Determine whether the logged-in user can enroll in the course"""
        # views pass the request along in the serializer's "context"
        return self.context["request"].user.can_enroll_in_course(obj)

    class Meta:
        model = Course
        fields = (
            "id",
            "name",
            "enrollment_start",
            "enrollment_open",
            "user_can_enroll",
        )


class SpacetimeSerializer(serializers.ModelSerializer):
    """Serializer for Spacetime objects. EXAMPLE: complete."""

    duration = serializers.SerializerMethodField()
    day_of_week = serializers.SerializerMethodField()

    def get_duration(self, obj):
        """Serialize the duration (a timedelta) as a number of seconds"""
        return obj.duration.total_seconds()

    def get_day_of_week(self, obj):
        """Serialize the day of the week as an ISO weekday (Monday = 1)"""
        return obj.day_number()

    class Meta:
        model = Spacetime
        fields = ("id", "day_of_week", "start_time", "duration", "location")


class MentorSerializer(serializers.ModelSerializer):
    """
    Serializer for Mentor objects. EXAMPLE: complete.

    `source` says where a value comes from. Dots follow relationships: mentor -> user -> email.
    """

    email = serializers.EmailField(source="user.email")

    class Meta:
        model = Mentor
        fields = ("id", "name", "email", "section")


class StudentSerializer(serializers.ModelSerializer):
    """Serializer for Student objects. EXAMPLE: complete."""

    class Meta:
        model = Student
        fields = ("id", "name", "course", "section", "active")


class SectionSerializer(serializers.ModelSerializer):
    """Serializer for Section objects, used whenever we send a section to the frontend."""

    # nested serializers: these become a list of objects, and an object
    spacetimes = SpacetimeSerializer(many=True)
    mentor = MentorSerializer()
    # BEGIN PROBLEM 3a
    # Declare two more fields:
    #   - course: the *name* of the section's course (hint: `source`, as in MentorSerializer)
    #   - num_students_enrolled: a SerializerMethodField, plus its get_... method
    # END PROBLEM 3a

    class Meta:
        model = Section
        # BEGIN PROBLEM 3b
        # Add "description", "course" and "num_students_enrolled".
        fields = ("id", "spacetimes", "mentor", "capacity")
        # END PROBLEM 3b


class SectionUpdateSerializer(serializers.ModelSerializer):
    """
    Validates the body of PATCH /api/sections/<id>/ (Problem 5).

    Only the fields listed here can be edited; anything else in the body is ignored.
    """

    class Meta:
        model = Section
        fields = ("capacity", "description")
