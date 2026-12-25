# Lab 2: Django Warm-up 🐻

> _In Lab 1, the backend was fake. Now make it real._

This lab is a small, backend-only warm-up for
[Project 1](https://github.com/csmberkeley/csm-tech-onboarding-proj1), about the size of
[Lab 1](https://github.com/csmberkeley/csm-tech-onboarding-lab01). You'll build the API behind a
mini Scheduler: list courses, show their sections, let coordinators edit a section, and let students
enroll and drop.

It uses **the same stack, conventions and file layout as
[`csm_web`](https://github.com/csmberkeley/csm_web)'s backend**:

- **Django** models, migrations and the ORM
- **Django REST Framework** (DRF) serializers and viewsets
- **pytest** for tests

You should know basic Python (classes, decorators, dictionaries). You don't need to know any Django
or SQL. Most of the code is already written, and much of it is there for you to copy patterns from.

---

## Table of Contents

- [Logistics](#logistics)
- [Setup](#setup)
- [How the app fits together](#how-the-app-fits-together)
- [Part A: Models](#part-a-models) (Problems 1–2)
- [Part B: Reading data](#part-b-reading-data) (Problems 3–4)
- [Part C: Changing data](#part-c-changing-data) (Problems 5–6)
- [Submitting](#submitting)
- [Appendix: ORM cheat sheet](#appendix-orm-cheat-sheet)
- [Appendix: Map to csm_web](#appendix-map-to-csm_web)
- [Appendix: Troubleshooting](#appendix-troubleshooting)

---

## Logistics

|            |                                                              |
| ---------- | ------------------------------------------------------------ |
| **Points** | 10 total                                                     |
| **Submit** | A pull request in **your private copy** of this repo         |
| **Help**   | Ask in the tech channel or ping your onboarding lead, early! |

### The autograder

```bash
python3 grader            # grade everything
python3 grader -q 2       # grade only Problem 2
python3 grader -v         # full output for failing tests
python3 grader --list     # problems, points, and files
```

A problem earns its points when **every** test in its file passes. The tests live in
`csm_web/scheduler/tests/lab/`. Read them: they're the exact spec, and they show how `csm_web`'s own
tests are written. **Don't edit the tests.**

You can also run pytest yourself, for example to run a single test:

```bash
cd csm_web
pytest scheduler/tests/lab/test_p2_models.py -k is_open
```

### Where to write code

Each problem's code goes between markers:

```python
# BEGIN PROBLEM 2a
raise NotImplementedError("Problem 2a not implemented: Course.is_open")
# END PROBLEM 2a
```

Replace the placeholder (including the `raise`). Helper functions are fine; please don't change
function signatures or the code outside the markers. All the imports you need are already there.

**Work in order.** Later problems call code from earlier ones.

---

## Setup

You need **Python 3.10+** (`python3 --version`).

1. **Make your own private copy.** On this repo's GitHub page, click **Use this template → Create
   a new repository**. Make your own account the owner, keep the name, and choose **Private**.
   Then add your onboarding lead under **Settings → Collaborators**.
2. Clone it, branch, and install the packages into a
   [virtual environment](https://docs.python.org/3/library/venv.html):

   ```bash
   git clone https://github.com/<your-github-username>/csm-tech-onboarding-lab02.git
   cd csm-tech-onboarding-lab02
   git switch -c lab02/<your-name>     # never work on main
   python3 -m venv .venv
   source .venv/bin/activate           # Windows: .venv\Scripts\activate
   pip install -r requirements.txt
   ```

   Run the `source` line again whenever you open a new terminal. Your prompt shows `(.venv)` when
   it's active.

3. Create the database, fill it with test data, and start the server:

   ```bash
   python csm_web/manage.py migrate
   python csm_web/manage.py createtestdata
   python csm_web/manage.py runserver
   ```

   The server reloads by itself when you save a file.

4. Open <http://localhost:8000/admin/> and log in as **`demo_user`** / **`pass`**. This is Django's
   built-in admin site, a quick way to look at and edit the database. Click around: find a section,
   its mentor, and its students.

5. Open <http://localhost:8000/api/sections/1/>. This is DRF's **browsable API**: real API
   responses, with a page around them. Then try <http://localhost:8000/api/courses/>. You'll get a
   yellow error page saying `Problem 4a not implemented`. That's expected!

6. In a second terminal, run `python3 grader`. You should get `0/10`.

There are two accounts to test with (the password is always `pass`):

| Username    | Who they are                                       |
| ----------- | -------------------------------------------------- |
| `demo_user` | an admin, and a **coordinator** for CS61A and CS70 |
| `oski`      | a regular user who isn't in any course yet         |

> **Tip.** Use a private browser window to be logged in as both at once. `oski` can't use the admin
> site, so log in from the **Log in** link at the top right of <http://localhost:8000/api/>.

---

## How the app fits together

**The database.** Each arrow is a foreign key, pointing from the model that has the field to the model
it refers to:

```
Spacetime ──section──► Section ──mentor──► Mentor ──course──► Course
(when & where)            ▲                                     ▲  ▲
                          │                                     │  │
                          └──section── Student ──course─────────┘  │
                                                                   │
                                       Coordinator ──course────────┘
```

`Mentor`, `Student` and `Coordinator` are **profiles**: each one also has a `user`, and links that
`User` to a `Course`.

Three things to remember:

- **A section has no `course` field.** Its course is its mentor's course: `section.mentor.course`.
- **A user has no "role" field.** Someone can be a student in CS61B and a mentor in CS61A. Their
  profiles say which.
- **We never delete students.** Dropping sets `active=False`, which keeps the history. So most
  queries about students need to **filter on `active=True`**.

**A request.** Here's what happens on `GET /api/courses/1/sections/`:

```
urls.py            matches the URL       →  CourseViewSet.sections(request, pk="1")
views/course.py    checks & queries      →  Section objects, from models.py
serializers.py     converts to JSON      →  {"id": 1, "capacity": 5, ...}
settings.py        (camel-case package)  →  num_students_enrolled becomes numStudentsEnrolled
```

**The API you're building:**

| Endpoint                           | Does                                     | Problem   |
| ---------------------------------- | ---------------------------------------- | --------- |
| `GET /api/courses/`                | lists courses                            | 4a        |
| `GET /api/courses/<id>/`           | gets one course                          | 4a        |
| `GET /api/courses/<id>/sections/`  | gets a course's sections, grouped by day | 4b        |
| `GET /api/sections/<id>/`          | gets one section                         | (done), 3 |
| `PATCH /api/sections/<id>/`        | edits a section (coordinators only)      | 5         |
| `PUT /api/sections/<id>/students/` | enrolls the logged-in user               | 6a        |
| `PATCH /api/students/<id>/drop/`   | drops a student                          | 6b        |

The first five are the endpoints Lab 1's mock API faked.

---

## Part A: Models

> **Before you start**, read Django's docs on [Models](https://docs.djangoproject.com/en/5.2/topics/db/models/)
> (up to "Relationships") and [Making queries](https://docs.djangoproject.com/en/5.2/topics/db/queries/)
> (up to "Lookups that span relationships"). Then read all of `scheduler/models.py`.

### Problem 1: A new field and its migration (1 pt)

**File:** `scheduler/models.py` · **Concepts:** model fields, migrations

Coordinators want to add a short note to a section, like "Online" or "Transfer students welcome".

**(a)** Add a `description` field to `Section`: a `CharField` of at most **100** characters that's
**allowed to be blank**.

**(b)** Changing `models.py` doesn't change the database. That takes a **migration**: a small Python
file describing the change. Django writes it for you:

```bash
python csm_web/manage.py makemigrations     # compare models.py to the migrations; write a new one
python csm_web/manage.py migrate            # apply it to your database
```

Open the new file in `scheduler/migrations/` and read it. It's code, so **commit it** along with your
change to `models.py`. That's how your teammates' databases, and the production one, get the same
column.

> **Hint.** `Course.title` is another `CharField`. For text, use only `blank=True`, and not
> `null=True`: "no description" should always be `""`, not sometimes `""` and sometimes `NULL`.

Now edit a section at <http://localhost:8000/admin/scheduler/section/>. The admin site picked up your
new field by itself.

```bash
python3 grader -q 1
```

### Problem 2: Model methods and queries (2 pts)

**File:** `scheduler/models.py` · **Concepts:** `filter`, `count`, `exists`, reverse accessors,
timezones

**(a) `Course.is_open()`** returns whether _now_ is strictly between `enrollment_start` and
`enrollment_end`. For "now", use `timezone.now()`.

**(b) `Section.current_student_count`** returns how many **active** students the section has.

**(c) `User.can_enroll_in_course(course)`** returns `True` only if **all** of these hold:

- the course is open
- the user isn't already an **active** student in that course (in any section)
- the user isn't a mentor for that course

> **Reverse accessors.** `Student` has a foreign key to `User`, so `student.user` works. Django also
> lets you go the other way: `user.student_set` is every `Student` pointing at that user. You can
> filter it like any query: `user.student_set.filter(course=course)`. A `related_name` replaces the
> default name, which is why it's `section.students` and not `section.student_set`.
> `Course.is_coordinator` is a complete example.

**Try your queries in the shell** before you put them in the file. Your models are already imported:

```bash
python csm_web/manage.py shell
```

```python
>>> section = Section.objects.first()
>>> section.students.all()
>>> section.students.filter(active=True)
>>> Course.objects.get(name="CS61C").is_open()
```

> **Watch out: don't count in Python.** `len(self.students.filter(...))` gives the right answer, but
> loads every student from the database just to count them. `.count()` has the database do it, and
> `.exists()` is the equivalent for "is there at least one?".

```bash
python3 grader -q 2
```

> ✅ **Git checkpoint.** `git add -p` skips brand-new files, so add the migration by name:
>
> ```bash
> git add csm_web/scheduler/migrations
> git add -p
> git commit -m "Add section descriptions and enrollment rules"
> ```

---

## Part B: Reading data

> **Before you start**, skim DRF's docs on
> [ModelSerializer](https://www.django-rest-framework.org/api-guide/serializers/#modelserializer) and
> [ViewSets](https://www.django-rest-framework.org/api-guide/viewsets/). Then read `urls.py` and
> `views/utils.py`.

### Problem 3: SectionSerializer (1 pt)

**File:** `scheduler/serializers.py` · **Concepts:** `ModelSerializer`, `source`,
`SerializerMethodField`

A serializer turns a model instance into a dictionary, which DRF then turns into JSON. Finish
`SectionSerializer` so that its output has three more keys:

| Key                     | Value                                                       |
| ----------------------- | ----------------------------------------------------------- |
| `description`           | the model field from Problem 1                              |
| `course`                | the **name** of the section's course, for example `"CS61A"` |
| `num_students_enrolled` | the number of active students (use Problem 2b)              |

**(a)** Declare the fields that aren't simply columns on `Section`. **(b)** List all three in
`Meta.fields`. A `ModelSerializer` handles `description` by itself, but only outputs what's listed.

> **Hint.** The serializers above it are complete examples: `MentorSerializer` uses `source`, and
> `CourseSerializer` uses `SerializerMethodField`. For `course`, use a `serializers.CharField`.

Refresh <http://localhost:8000/api/sections/1/>. Notice that `num_students_enrolled` shows up as
`numStudentsEnrolled`. The `djangorestframework-camel-case` package converts every key, so Python
stays `snake_case` and TypeScript stays `camelCase`.

```bash
python3 grader -q 3
```

### Problem 4: Course endpoints (2 pts)

**File:** `scheduler/views/course.py` · **Concepts:** `get_queryset`, field lookups, lookups across
relationships, `@action`

**(a) `get_queryset()`** returns the courses to show:

- only courses whose `valid_until` is **today or later**
- sorted by `name`

That's all you write for `GET /api/courses/` and `GET /api/courses/<id>/`. The viewset inherits the
rest from DRF: `viewset_with("list", "retrieve")` picks which built-in endpoints it gets.

**(b) `sections(request, pk)`** returns a `Response` with this dictionary:

```python
{
    "userIsCoordinator": ...,  # is request.user a coordinator for this course?
    "sections": ...,           # this course's sections, passed through group_sections_by_day
}
```

Look up the course with `get_object_or_error(self.get_queryset(), pk=pk)`. Read that helper in
`views/utils.py`. It's from `csm_web`, and you'll use it all the time. If the course doesn't exist,
the response is a **404**. If it exists but isn't in the queryset you passed (here, because the course
is over), the response is a **403**.

> **Hint.** Double underscores follow relationships inside a query. For example,
> `Student.objects.filter(section__mentor=mentor)` finds the students in a mentor's section. How do
> you get from a `Section` to its course?

Open <http://localhost:8000/api/courses/>. You should see CS61A, CS61B, CS61C and CS70, but not CS88,
which is over. Then try <http://localhost:8000/api/courses/1/sections/>.

```bash
python3 grader -q 4
```

> ✅ **Git checkpoint.** Commit Part B.

---

## Part C: Changing data

> **Before you start**, read this short guide to picking a status code:
>
> | Code              | Meaning                                    | In a view                                               |
> | ----------------- | ------------------------------------------ | ------------------------------------------------------- |
> | `200 OK`          | it worked, and here's the result           | `return Response(data)`                                 |
> | `201 Created`     | it worked, and something new exists        | `return Response(data, status=status.HTTP_201_CREATED)` |
> | `204 No Content`  | it worked, and there's nothing to say      | `return Response(status=status.HTTP_204_NO_CONTENT)`    |
> | `400 Bad Request` | the request body is invalid                | `serializer.is_valid(raise_exception=True)`             |
> | `403 Forbidden`   | we know who you are, and you can't do that | `raise PermissionDenied("Why not")`                     |
> | `404 Not Found`   | there's no such thing                      | `get_object_or_error(...)`                              |
>
> For errors, **raise** an exception instead of returning a `Response`. DRF catches it and builds the
> response.

### Problem 5: Editing a section (2 pts)

**File:** `scheduler/views/section.py`, `partial_update` · **Concepts:** permissions, validation

`PATCH /api/sections/<id>/` updates a section's `capacity`, `description`, or both.

| Situation                                                  | Result                                                               |
| ---------------------------------------------------------- | -------------------------------------------------------------------- |
| no such section                                            | `404` (done for you)                                                 |
| the user isn't a coordinator **for this section's course** | `403`, `PermissionDenied("Only coordinators can edit a section.")`   |
| the body is invalid (say, a 101-character description)     | `400`                                                                |
| otherwise                                                  | save it, then `200` with the whole section, from `SectionSerializer` |

> **Writing with a serializer.** Serializers also work in the other direction. They check data coming
> in, then save it to a model instance:
>
> ```python
> serializer = SomeSerializer(instance, data=request.data, partial=True)
> serializer.is_valid(raise_exception=True)  # invalid? stop here with a 400
> serializer.save()                          # updates `instance` and saves it
> ```
>
> `partial=True` means "fields can be left out", which is what makes it a PATCH.

> **Why check permissions here?** Lab 1's frontend hid the Edit button from everyone but
> coordinators. That's just for looks: anyone can send a request without using our frontend. The
> backend is the only place where permissions are really enforced.

Try it as `demo_user`: open <http://localhost:8000/api/sections/1/>, edit the JSON in the form at the
bottom, and press **PATCH**. Then log in as `oski` and try the same thing.

```bash
python3 grader -q 5
```

### Problem 6: Enrolling and dropping (2 pts)

**Files:** `scheduler/views/section.py` and `scheduler/views/student.py` · **Concepts:** ordered
checks, creating and updating rows, soft deletion

**(a) `PUT /api/sections/<id>/students/`** enrolls the logged-in user (`request.user`). Check these
**in order**:

| Check                                          | If it fails: `403` with this exact message     |
| ---------------------------------------------- | ---------------------------------------------- |
| the user can enroll in the course (Problem 2c) | `You cannot enroll in this course.`            |
| the section has an open seat (Problem 2b)      | `There is no space available in this section.` |

Then enroll them, and return `{"id": <the student's id>}` with a `201`.

> **Watch out: re-enrolling.** Say Oski enrolls, drops, then changes his mind. His old `Student` row
> is still there with `active=False`, and `unique_together` allows only one row per user per section,
> so creating a second one crashes. Look for an existing row first, and reactivate it if there is one.
> `.filter(...).first()` returns the first match, or `None`.

**(b) `PATCH /api/students/<id>/drop/`** drops a student. Here `<id>` is a **student** id, not a user
id or a section id.

| Situation                                                                | Result                                                                        |
| ------------------------------------------------------------------------ | ----------------------------------------------------------------------------- |
| no such student                                                          | `404`                                                                         |
| the user is neither **that student** nor a **coordinator** of the course | `403`, `PermissionDenied("You do not have permission to drop this student.")` |
| otherwise                                                                | set `active` to `False` and save, then `204`                                  |

Try it as `oski`: go to <http://localhost:8000/api/sections/1/students/> and press **PUT**. (The page
says "405 Method Not Allowed" at first. That's fine: your browser sent a GET, and this endpoint only
takes PUT.) Use the `id` you get back to drop at `/api/students/<id>/drop/`, then enroll again. You
should get the same `id`. Section 2 is full, so try that one too.

```bash
python3 grader -q 6
```

> ✅ **Git checkpoint.** Commit Part C.

---

## Submitting

1. `python3 grader` shows **10/10**.
2. Review your own diff the way a reviewer would: `git diff main...HEAD`. Remove stray `print`s, make
   sure you only changed code between the markers, and check that **your migration is there**.
3. Run `black csm_web` and `isort csm_web` (csm_web's Python formatters) and commit the result.
4. Push and open a PR into **your own repo's** `main`:
   ```bash
   git push -u origin HEAD
   ```
   In the PR description, write:
   - which problem took longest, and what finally made it click
   - one question you still have about Django or DRF
5. Request a review from your onboarding lead. Then move on to
   [Project 1](https://github.com/csmberkeley/csm-tech-onboarding-proj1). Its Phases 1 and 2 use these
   same skills to answer a new question: what happens when a section is full?

### Extra (ungraded)

- **Connect Lab 1's frontend to your backend.** In your Lab 1 repo's `webpack.config.js`, replace the
  whole `setupMiddlewares: ...` option with this, which sends API requests to Django:

  ```js
  proxy: [{ context: ["/api"], target: "http://localhost:8000" }];
  ```

  Log in at <http://localhost:8000/admin/>, run `npm start` in Lab 1, and open
  <http://localhost:8080>. That's your full-stack app! Edit a description, then find it in the admin
  site.

- **Write a test** for a case nobody covered. For example, what should happen if a coordinator lowers a
  section's capacity below its number of students?
- **Hunt down extra queries.** `GET /api/courses/<id>/sections/` runs several queries _per section_.
  This is the "N+1 problem". Reduce it with
  [`select_related` and `prefetch_related`](https://docs.djangoproject.com/en/5.2/ref/models/querysets/#select-related),
  then compare with `get_sections_by_day` in csm_web's `views/course.py`.

---

## Appendix: ORM cheat sheet

| I want to…                        | Code                                                     |
| --------------------------------- | -------------------------------------------------------- |
| get every row                     | `Course.objects.all()`                                   |
| get exactly one (or an exception) | `Course.objects.get(name="CS61A")`                       |
| get the matching rows             | `Student.objects.filter(active=True, course=course)`     |
| leave rows out                    | `Student.objects.exclude(active=True)`                   |
| compare with ≥, >, ≤, <           | `filter(capacity__gte=5)`, `__gt`, `__lte`, `__lt`       |
| follow a relationship             | `Student.objects.filter(section__mentor=mentor)`         |
| go backwards                      | `user.student_set.all()`, `section.students.all()`       |
| sort                              | `.order_by("name")`, or `.order_by("-name")` for reverse |
| get the first match or `None`     | `.first()`                                               |
| count / check for any             | `.count()` / `.exists()`                                 |
| create a row                      | `Student.objects.create(user=user, ...)`                 |
| change a row                      | `student.active = False`, then `student.save()`          |

## Appendix: Map to csm_web

| In this lab                     | In csm_web (`csm_web/…`)                                           |
| ------------------------------- | ------------------------------------------------------------------ |
| `csm_web/settings.py`           | same file, plus Postgres, Google login, and production settings    |
| `scheduler/models.py`           | same file, with more models (attendance, waitlists, resources, …)  |
| `Section.description`           | same field, added in one of its many migrations                    |
| `User.can_enroll_in_course`     | same method, plus restricted courses and priority enrollment       |
| `scheduler/serializers.py`      | same file; `SectionSerializer` has more fields                     |
| `views/utils.py`                | same file; `get_object_or_error` and `viewset_with` are identical  |
| `CourseViewSet.sections`        | same endpoint; the grouping happens in the database                |
| `SectionViewSet.partial_update` | same endpoint, but it replies with `202`/`422` and an empty body   |
| `SectionViewSet.students`       | same endpoint; coordinators can also enroll other people           |
| `StudentViewSet.drop`           | same endpoint; coordinators can also ban a student from the course |
| `createtestdata`                | same command, with random data                                     |
| `tests/lab/`                    | `scheduler/tests/` (also pytest)                                   |

## Appendix: Troubleshooting

**`ModuleNotFoundError: No module named 'django'`.** Your virtual environment isn't active. Run
`source .venv/bin/activate` from the repo root.

**`no such column: scheduler_section.description`** in the browser. You haven't run `migrate`. In the
**grader**, it means the migration file is missing, so run `makemigrations`.

**`no such table`.** Run `python csm_web/manage.py migrate`.

**My database is a mess.** `python csm_web/manage.py createtestdata` wipes it and starts over. Ids keep
counting up, so to get section 1 back, stop the server, delete `csm_web/db.sqlite3`, and run `migrate`
and then `createtestdata`.

**`Expected a Response ... but received a <class 'NoneType'>`.** Your view didn't return anything. Every
path through a view has to `return Response(...)` or raise an exception.

**`403` with "Authentication credentials were not provided."** You're not logged in.

**`403` with "CSRF Failed".** Log in again, then refresh the page.

**Port 8000 is in use.** Stop the other process, or run `python csm_web/manage.py runserver 8001`.
