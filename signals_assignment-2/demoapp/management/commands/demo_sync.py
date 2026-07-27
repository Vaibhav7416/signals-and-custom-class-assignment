"""
Question 1: Are Django signals synchronous or asynchronous by default?

ANSWER: SYNCHRONOUS.

Logic of the proof:
  * The post_save receiver sleeps for 3 seconds.
  * We time how long Book.objects.create(...) takes in the caller.
  * If signals were asynchronous, create() would return almost instantly
    (elapsed ~0s) and the "AFTER" line would print before the receiver
    finished.
  * Observed: elapsed >= 3s, and the receiver's prints appear BETWEEN the
    caller's "BEFORE" and "AFTER" prints -> the caller was blocked while
    the receiver ran -> synchronous.

Run with:  python manage.py demo_sync
"""
import time

from django.core.management.base import BaseCommand

from demoapp import signals
from demoapp.models import Book


class Command(BaseCommand):
    help = "Proves signals are synchronous by default"

    def handle(self, *args, **options):
        signals.DEMO_SYNC = True

        print(f"[caller]  BEFORE save at {time.strftime('%H:%M:%S')}")
        start = time.time()
        Book.objects.create(title="Sync Test")
        elapsed = time.time() - start
        print(f"[caller]  AFTER  save at {time.strftime('%H:%M:%S')}")
        print(f"[caller]  Book.objects.create() blocked for {elapsed:.2f}s")

        assert elapsed >= 3, "would only fail if signals were asynchronous"
        print("\nCONCLUSION: the caller was blocked for the full 3s the "
              "receiver slept -> signals are SYNCHRONOUS by default.")
