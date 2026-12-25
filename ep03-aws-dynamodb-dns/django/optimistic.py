from django.db import transaction
from django.db.models import F


def update_if_unchanged(model, pk, data, expected_version):
    """Update only if the version is unchanged. Returns True on success."""
    rows = model.objects.filter(pk=pk, version=expected_version).update(data=data, version=F("version") + 1)
    return rows == 1  # 0 = stale: reload and retry, with a limit


def update_with_lock(model, pk, data):
    """Or lock the row for the whole read-modify-write."""
    with transaction.atomic():
        obj = model.objects.select_for_update().get(pk=pk)
        obj.data = data
        obj.save(update_fields=["data"])
