# CSM Tech Onboarding · Lab 2: Django Warm-up

A short, backend-only lab for new CSM Tech members, to do after
[Lab 1](https://github.com/csmberkeley/csm-tech-onboarding-lab01) and **before**
[Project 1](https://github.com/csmberkeley/csm-tech-onboarding-proj1). In Lab 1, a mock API stood in
for the backend. Here you'll fill in the skeleton of the real one, using the same stack and
conventions as [`csm_web`](https://github.com/csmberkeley/csm_web)'s backend: Django, Django REST
Framework, and pytest.

No Docker, Postgres or Node needed: the database is a single SQLite file.

| Part              | You'll learn                                               | Problems |
| ----------------- | ---------------------------------------------------------- | -------- |
| A · Models        | fields, migrations, the ORM, reverse accessors             | 1–2      |
| B · Reading data  | serializers, viewsets, querysets, custom endpoints         | 3–4      |
| C · Changing data | permissions, validation, status codes, enrolling, dropping | 5–6      |

## 👉 Start here: [the lab spec](onboarding/SPEC.md)

## Quick start

This repo is a **template**: click **Use this template → Create a new repository** (keep it
private), then:

```bash
git clone https://github.com/<your-github-username>/csm-tech-onboarding-lab02.git
cd csm-tech-onboarding-lab02
git switch -c lab02/<your-name>
python3 -m venv .venv
source .venv/bin/activate                    # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python csm_web/manage.py migrate             # create the database
python csm_web/manage.py createtestdata      # fill it with fake courses
python csm_web/manage.py runserver           # http://localhost:8000
python3 grader                               # the autograder (see `python3 grader --help`)
```

Requires Python 3.10+.

## Layout

```
csm_web/                    ← same paths as in csm_web
├── manage.py               ← runs Django commands
├── csm_web/settings.py     ← settings (nothing to change)
└── scheduler/
    ├── models.py           ← database tables (Problems 1, 2)
    ├── migrations/         ← changes to those tables over time (Problem 1)
    ├── serializers.py      ← models → JSON (Problem 3)
    ├── urls.py             ← URLs → views
    ├── views/              ← API endpoints (Problems 4, 5, 6)
    └── tests/lab/          ← one pytest file per problem
onboarding/SPEC.md          ← the lab spec
grader                      ← python3 grader
```

## For staff

- Keep solutions out of the public template. Students should make private copies, as in Project 1.
- To add or change a problem: edit `PROBLEMS` in `grader`, add a test file in
  `csm_web/scheduler/tests/lab/`, and update `onboarding/SPEC.md`.
- If you change a model, delete `0001_initial.py` and regenerate it with `makemigrations`, so that
  students start from a single migration. It must **not** contain `Section.description` (Problem 1).
- The fake data is in `csm_web/scheduler/management/commands/createtestdata.py`.
