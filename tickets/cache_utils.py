from uuid import uuid4
from django.core.cache import cache


def get_stats_cache_key(user):
    version = cache.get_or_set(
        "ticket_stats_version",
        lambda: uuid4().hex,
        timeout=None
    )

    return f"ticket_stats:{user.id}:{user.role}:{version}"


def invalidate_ticket_stats():
    cache.set(
        "ticket_stats_version",
        uuid4().hex,
        timeout=None
    )