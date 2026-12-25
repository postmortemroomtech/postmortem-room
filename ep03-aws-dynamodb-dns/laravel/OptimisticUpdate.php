<?php
// Update only if the row still has the version we read. Returns false if it was changed meanwhile.
use Illuminate\Support\Facades\DB;

function updateIfUnchanged(int $id, string $data, int $expectedVersion): bool
{
    $rows = DB::table('plans')
        ->where('id', $id)
        ->where('version', $expectedVersion)
        ->update(['data' => $data, 'version' => $expectedVersion + 1]);

    return $rows === 1; // 0 = stale: reload and retry, with a limit
}

// Or lock the row for the whole read-modify-write:
// DB::transaction(function () use ($id) {
//     $plan = DB::table('plans')->where('id', $id)->lockForUpdate()->first();
//     ...
// });
