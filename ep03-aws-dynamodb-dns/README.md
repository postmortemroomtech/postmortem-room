# Ep 03: AWS US-EAST-1, Oct 19-20 2025: a DNS race condition

Source: [AWS summary of the Amazon DynamoDB service disruption in Northern Virginia (US-EAST-1)](https://aws.amazon.com/message/101925/)

## What happened (short, times are Pacific)
1. Two DNS automation parts run for DynamoDB: a Planner makes DNS plans, and Enactors apply them to Route 53.
2. One Enactor was very slow and held an old plan. A second Enactor applied a much newer plan.
3. The slow Enactor then applied its old plan over the new one (its freshness check had run long before). The second Enactor's clean-up then deleted that old plan, which was now the active one.
4. All IP addresses for `dynamodb.us-east-1.amazonaws.com` were removed. The record was empty from 11:48 PM. DNS was restored at 2:25 AM.
5. EC2 (DWFM leases), network load balancer health checks and Lambda then failed in turn. AWS marks the event as ended at 2:20 PM.

## Bug 1: a stale write overwrites newer data
[`python/version_guard.py`](python/version_guard.py): an update that only succeeds if the row still has the version you read. If it returns 0 rows, reload and retry.
```bash
cd python && python -m pytest -q
```
Framework versions: [`laravel/OptimisticUpdate.php`](laravel/OptimisticUpdate.php), [`django/optimistic.py`](django/optimistic.py).

## Bug 2: a clean-up job that can delete what is in use
`guarded_delete` in the same Python file refuses to delete the active row, and stops (so a human is alerted) if one run wants to delete more than 10% of the rows.

## Your 2-minute check
1. Find a job that reads, waits, then writes. Does the write check a version?
2. Find your clean-up jobs. Can they delete the active record?
3. Is there a limit and an alert?
