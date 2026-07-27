"""
Question 3: Do Django signals run in the same database transaction
            as the caller, by default?

ANSWER: YES, same transaction (for signals like post_save that fire while
the caller's transaction is open).

Logic of the proof (two independent checks):

  Proof A - visibility of uncommitted data:
    Inside transaction.atomic(), we save a Book. The post_save receiver
    queries the DB and CAN already see the uncommitted row, and
    connection.in_atomic_block is True inside the receiver. That is only
    possible if the receiver reads through the caller's open transaction.

  Proof B - shared rollback:
    The receiver raises an exception. Since the receiver runs inside the
    caller's atomic block, the whole transaction aborts, and after the
    rollback the row does NOT exist in the database. If the receiver had
    its own transaction, the caller's INSERT would have survived.

Run with:  python manage.py demo_transaction
"""
from django.core.management.base import BaseCommand
from django.db import transaction

from demoapp import signals
from demoapp.models import Book


class Command(BaseCommand):
    help = "Proves signals share the caller's DB transaction"

    def handle(self, *args, **options):
        signals.DEMO_TRANSACTION = True

        try:
            with transaction.atomic():
                print("[caller]   saving Book inside transaction.atomic() ...")
                Book.objects.create(title="Transaction Test")
                print("[caller]   this line never runs - receiver raised")
        except RuntimeError as e:
            print(f"[caller]   caught exception from receiver: {e}")

        exists_after = Book.objects.filter(title="Transaction Test").exists()
        print(f"[caller]   receiver saw in_atomic_block = "
              f"{signals.signal_log['in_atomic_block']}")
        print(f"[caller]   receiver could see the uncommitted row = "
              f"{signals.signal_log['visible_inside']}")
        print(f"[caller]   row exists after rollback = {exists_after}")

        assert signals.signal_log['in_atomic_block'] is True
        assert signals.signal_log['visible_inside'] is True
        assert exists_after is False

        print("\nCONCLUSION: the receiver ran inside the caller's open "
              "atomic block, saw its uncommitted data, and its exception "
              "rolled the caller's INSERT back -> signals run in the SAME "
              "DATABASE TRANSACTION as the caller.")
