# Ep 02: GitLab, Jan 31 2017: backups that failed in silence

Source: [GitLab postmortem of the database outage of January 31](https://about.gitlab.com/blog/postmortem-of-database-outage-of-january-31/)

## What happened (short)
1. About 17:20 UTC an engineer made a manual snapshot of production for a staging test.
2. About 23:00 UTC the standby fell behind and had to be rebuilt by hand with `pg_basebackup`, which hung silently.
3. About 23:30 UTC a command to empty the data directory ran on the primary instead of the standby. About 300 GB was removed.
4. The planned backups did not help: the `pg_dump` job used version 9.2 against a 9.6 database and its error emails were rejected (DMARC), Azure snapshots were off for database servers, and the standby was wiped too.
5. The manual snapshot from about 6 hours earlier was used. Copying it back took about 18 hours. About 6 hours of data was lost.

## Bug 1: a backup job that fails in silence
[`python/backup_check.py`](python/backup_check.py) checks that the newest backup file is recent and not tiny, and exits non-zero so cron or CI can alert a chat channel.
```bash
cd python && python -m pytest -q
python backup_check.py /var/backups/db --max-age-hours 24 --min-size-mb 10
```
Framework versions: [`laravel/CheckBackupFreshness.php`](laravel/CheckBackupFreshness.php), [`django/check_backup.py`](django/check_backup.py).

## Bug 2: a backup nobody ever restored
Once a month, restore the latest backup into an empty scratch database and count the rows in your biggest table. If the number looks right, the backup is real. Put it in your calendar.

## Your 2-minute check
1. Is there a backup file from the last 24 hours, and is its size normal?
2. Who gets the alert if the backup fails tonight?
3. When did you last restore one?
