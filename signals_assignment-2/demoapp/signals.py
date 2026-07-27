"""
Signal receivers for the three demonstrations.

Each receiver is deliberately "noisy": it prints thread ids, timestamps,
and sleeps, so that the caller (the management commands in
demoapp/management/commands/) can conclusively prove:

  Q1. Signals run SYNCHRONOUSLY (the caller is blocked while the
      receiver sleeps).
  Q2. Signals run in the SAME THREAD as the caller (identical
      threading.get_ident() values).
  Q3. Signals run in the SAME DATABASE TRANSACTION as the caller
      (a receiver raising an exception rolls back the caller's save;
      and inside the receiver the caller's uncommitted row is visible).
"""

import threading
import time

from django.db import connection
from django.db.models.signals import post_save
from django.dispatch import receiver

from .models import Book

# ---------------------------------------------------------------------------
# Shared state that the management commands read after triggering the signal.
# ---------------------------------------------------------------------------
signal_log = {}

# Flags the commands flip on to activate only the receiver they need.
DEMO_SYNC = False
DEMO_THREAD = False
DEMO_TRANSACTION = False


@receiver(post_save, sender=Book)
def q1_sync_receiver(sender, instance, **kwargs):
    """Q1: sleep for 3 seconds. If signals were asynchronous, the caller's
    total elapsed time would be ~0s. Because they are synchronous, the
    caller measures >= 3s."""
    if not DEMO_SYNC:
        return
    print(f"[receiver] started  at {time.strftime('%H:%M:%S')} ... sleeping 3s")
    time.sleep(3)
    signal_log['receiver_finished_at'] = time.time()
    print(f"[receiver] finished at {time.strftime('%H:%M:%S')}")


@receiver(post_save, sender=Book)
def q2_thread_receiver(sender, instance, **kwargs):
    """Q2: record the thread identity inside the receiver so the caller can
    compare it with its own."""
    if not DEMO_THREAD:
        return
    signal_log['receiver_thread_id'] = threading.get_ident()
    signal_log['receiver_thread_name'] = threading.current_thread().name
    print(f"[receiver] thread id   = {threading.get_ident()}")
    print(f"[receiver] thread name = {threading.current_thread().name}")


@receiver(post_save, sender=Book)
def q3_transaction_receiver(sender, instance, **kwargs):
    """Q3: two independent proofs that we are inside the caller's transaction.

    Proof A (visibility): even though the caller has NOT committed yet,
    this receiver can already see the new row via the ORM -> we are reading
    the same uncommitted transaction state.

    Proof B (rollback): we raise an exception. If the receiver ran in a
    separate transaction, the caller's INSERT would survive. Because we share
    the transaction, the atomic block aborts and the row is rolled back.
    """
    if not DEMO_TRANSACTION:
        return
    signal_log['in_atomic_block'] = connection.in_atomic_block
    signal_log['visible_inside'] = Book.objects.filter(pk=instance.pk).exists()
    print(f"[receiver] connection.in_atomic_block = {connection.in_atomic_block}")
    print(f"[receiver] uncommitted row visible inside receiver = "
          f"{signal_log['visible_inside']}")
    print("[receiver] raising exception to force a rollback ...")
    raise RuntimeError("boom from signal receiver")
