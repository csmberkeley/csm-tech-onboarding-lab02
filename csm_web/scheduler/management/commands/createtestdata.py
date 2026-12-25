"""
Fill the database with test data:

    python csm_web/manage.py createtestdata

This DELETES everything already in the database first, so you can also use it to start over.
"""

from datetime import time, timedelta

from django.core.management import BaseCommand
from django.db import transaction
from django.utils import timezone
from scheduler.models import (
    Coordinator,
    Course,
    Mentor,
    Section,
    Spacetime,
    Student,
    User,
)

PASSWORD = "pass"

# name, title, enrollment starts/ends and course ends (in days from today)
COURSES = [
    ("CS61A", "Structure and Interpretation of Computer Programs", -7, 30, 90),
    ("CS61B", "Data Structures", -5, 30, 90),
    ("CS61C", "Machine Structures", 14, 44, 100),  # not open yet; no sections yet
    ("CS70", "Discrete Mathematics and Probability Theory", -3, 30, 90),
    ("CS88", "Computational Structures in Data Science", -200, -170, -60),  # over
]

# course, mentor, capacity, number enrolled, [(day, hour, location)]
SECTIONS = [
    ("CS61A", "Ada Lovelace", 5, 3, [("Monday", 10, "Soda 380")]),
    ("CS61A", "Alan Turing", 4, 4, [("Monday", 15, "Cory 241")]),  # full
    (
        "CS61A",
        "Grace Hopper",
        5,
        1,
        [("Tuesday", 17, "Soda 405"), ("Thursday", 17, "Soda 405")],
    ),
    ("CS61B", "Barbara Liskov", 5, 2, [("Wednesday", 11, "Evans 9")]),
    ("CS61B", "Edsger Dijkstra", 3, 2, [("Friday", 14, "Wheeler 108")]),
    ("CS70", "Emmy Noether", 5, 0, [("Wednesday", 9, "Dwinelle 79")]),
    ("CS88", "Katherine Johnson", 5, 0, [("Friday", 12, "Online")]),
]


def create_user(full_name, username=None, **kwargs):
    """Create a user whose password is PASSWORD."""
    first_name, last_name = full_name.split(" ")
    username = username or f"{first_name}_{last_name}".lower()
    return User.objects.create_user(
        username=username,
        email=f"{username}@example.com",
        password=PASSWORD,
        first_name=first_name,
        last_name=last_name,
        **kwargs,
    )


class Command(BaseCommand):
    help = "Deletes everything in the database, then creates test data."

    @transaction.atomic
    def handle(self, *args, **options):
        # deleting these cascades to everything else (on_delete=models.CASCADE)
        User.objects.all().delete()
        Course.objects.all().delete()

        now = timezone.now()
        today = timezone.localdate()
        courses = {
            name: Course.objects.create(
                name=name,
                title=title,
                enrollment_start=now + timedelta(days=start),
                enrollment_end=now + timedelta(days=end),
                valid_until=today + timedelta(days=valid),
            )
            for name, title, start, end, valid in COURSES
        }

        demo_user = create_user(
            "Demo User", username="demo_user", is_staff=True, is_superuser=True
        )
        for name in ("CS61A", "CS70"):
            Coordinator.objects.create(user=demo_user, course=courses[name])
        create_user("Oski Bear", username="oski")

        student_number = 0
        for course_name, mentor_name, capacity, enrolled, spacetimes in SECTIONS:
            course = courses[course_name]
            mentor = Mentor.objects.create(user=create_user(mentor_name), course=course)
            section = Section.objects.create(mentor=mentor, capacity=capacity)
            for day, hour, location in spacetimes:
                Spacetime.objects.create(
                    section=section,
                    day_of_week=day,
                    start_time=time(hour),
                    location=location,
                )
            for _ in range(enrolled):
                student_number += 1
                user = create_user(f"Student {student_number}")
                Student.objects.create(user=user, course=course, section=section)

        self.stdout.write(self.style.SUCCESS("Created test data. You can log in as:"))
        self.stdout.write(
            f"  demo_user / {PASSWORD}   admin, and coordinator for CS61A and CS70"
        )
        self.stdout.write(f"  oski / {PASSWORD}        not in any course yet")
