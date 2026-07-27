"""
Question 2: Do Django signals run in the same thread as the caller?

ANSWER: YES, same thread.

Logic of the proof:
  * The caller records threading.get_ident() before saving.
  * The post_save receiver records threading.get_ident() when it runs.
  * We compare the two. If Django dispatched signals to a worker thread,
    the identities would differ. They are identical -> same thread.
  * As a stronger check, we also fire a save from a *different* thread and
    show the receiver's thread id follows the caller (it matches the new
    thread's id, not the main thread's) -> the receiver always executes on
    whichever thread triggered the signal.

Run with:  python manage.py demo_thread
"""
import threading

from django.core.management.base import BaseCommand
from django.db import connection

from demoapp import signals
from demoapp.models import Book


class Command(BaseCommand):
    help = "Proves signals run in the caller's thread"

    def handle(self, *args, **options):
        signals.DEMO_THREAD = True

        # --- Part 1: trigger from the main thread -------------------------
        caller_id = threading.get_ident()
        print(f"[caller]   main thread id = {caller_id} "
              f"({threading.current_thread().name})")
        Book.objects.create(title="Thread Test (main)")
        receiver_id = signals.signal_log['receiver_thread_id']
        assert caller_id == receiver_id
        print(f"--> caller id == receiver id : {caller_id == receiver_id}\n")

        # --- Part 2: trigger from a worker thread -------------------------
        result = {}

        def save_from_worker():
            result['worker_id'] = threading.get_ident()
            print(f"[caller]   worker thread id = {result['worker_id']} "
                  f"({threading.current_thread().name})")
            Book.objects.create(title="Thread Test (worker)")
            connection.close()

        t = threading.Thread(target=save_from_worker, name="worker-thread")
        t.start()
        t.join()
        assert result['worker_id'] == signals.signal_log['receiver_thread_id']
        print(f"--> worker id == receiver id : "
              f"{result['worker_id'] == signals.signal_log['receiver_thread_id']}")

        print("\nCONCLUSION: the receiver's thread identity always matches "
              "the thread that called save() -> signals run in the SAME "
              "THREAD as the caller.")
