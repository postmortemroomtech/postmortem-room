# myapp/management/commands/check_backup.py
# Run daily from cron or a scheduler. Raise or alert loudly, not only by email.
import time
from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError


class Command(BaseCommand):
    help = "Fail if the newest backup is old or tiny"

    def add_arguments(self, parser):
        parser.add_argument("--hours", type=float, default=24)
        parser.add_argument("--min-mb", type=float, default=1)

    def handle(self, *args, **opts):
        files = [p for p in Path(settings.BACKUP_DIR).iterdir() if p.is_file()]
        if not files:
            raise CommandError("No backup files found")
        latest = max(files, key=lambda p: p.stat().st_mtime)
        age_h = (time.time() - latest.stat().st_mtime) / 3600
        size_mb = latest.stat().st_size / 1048576
        if age_h > opts["hours"] or size_mb < opts["min_mb"]:
            raise CommandError(f"Backup problem: {latest.name} is {age_h:.1f} h old and {size_mb:.2f} MB")
        self.stdout.write("Backup looks fresh")
