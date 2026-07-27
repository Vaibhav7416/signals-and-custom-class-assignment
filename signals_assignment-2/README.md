# Django Signals Assignment

A complete Django project answering three questions about Django signals,
each backed by a runnable proof, plus a custom `Rectangle` class.

## Setup

```bash
pip install django
python manage.py migrate
```

## Interactive UI

```bash
python manage.py runserver
```

Open http://127.0.0.1:8000/ — a single page with four interactive
simulations (one per question + the Rectangle iterator). Each animation
mirrors the corresponding management command, so the visuals and the
terminal output tell the same story. No external dependencies; plain
HTML/CSS/JS served by the Django view `demoapp.views.index`.

## Question 1 — Synchronous or asynchronous?

**Answer: Synchronous (by default).**

```bash
python manage.py demo_sync
```

Logic: the `post_save` receiver sleeps 3 seconds. We time
`Book.objects.create()` in the caller. It blocks for ~3s, and the
receiver's prints appear *between* the caller's BEFORE/AFTER prints.
If signals were async, `create()` would return instantly.

## Question 2 — Same thread as the caller?

**Answer: Yes.**

```bash
python manage.py demo_thread
```

Logic: caller and receiver both record `threading.get_ident()` — the
values are identical. We repeat the save from a spawned worker thread
and the receiver's thread id follows the caller into that thread too.

## Question 3 — Same database transaction as the caller?

**Answer: Yes (for signals fired while the transaction is open, e.g. post_save).**

```bash
python manage.py demo_transaction
```

Logic (two independent proofs):
1. Inside the receiver, `connection.in_atomic_block` is `True` and the
   caller's *uncommitted* row is already visible via the ORM.
2. The receiver raises an exception; the caller's INSERT is rolled back
   (row does not exist afterwards). That is only possible if both share
   one transaction.

## Rectangle class

```bash
python rectangle.py
```

Iterating an instance yields `{'length': <L>}` then `{'width': <W>}`.

## Project layout

```
signals_assignment/
├── manage.py
├── rectangle.py
├── signals_assignment/settings.py, urls.py, ...
└── demoapp/
    ├── models.py        # Book model
    ├── signals.py       # the three post_save receivers
    ├── apps.py          # connects signals in ready()
    ├── views.py         # serves the interactive UI at /
    ├── templates/demoapp/index.html   # the UI page
    └── management/commands/
        ├── demo_sync.py
        ├── demo_thread.py
        └── demo_transaction.py
```
