from django.db import transaction
from django.db.models.signals import post_save, post_delete
from django.dispatch import receiver

from .models import Ticket
from .cache_utils import invalidate_ticket_stats


@receiver(post_save, sender=Ticket)
@receiver(post_delete, sender=Ticket)
def ticket_changed(sender, instance, **kwargs):
    transaction.on_commit(invalidate_ticket_stats)