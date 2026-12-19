<?php

namespace App\Support;

use Illuminate\Support\Facades\DB;

class ColumnReader
{
    /** BUG: duplicates columns when another schema has the same table. */
    public function columnsUnsafe(string $table): array
    {
        return DB::table('information_schema.columns')
            ->where('table_name', $table)
            ->pluck('column_name')
            ->all();
    }

    /** FIX: scope to the connection's database. (Schema::getColumnListing($table) also does this.) */
    public function columns(string $table): array
    {
        return DB::table('information_schema.columns')
            ->where('table_name', $table)
            ->where('table_schema', DB::connection()->getDatabaseName())
            ->pluck('column_name')
            ->all();
    }
}
