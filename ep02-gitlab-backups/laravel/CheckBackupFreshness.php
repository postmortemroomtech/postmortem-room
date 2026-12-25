<?php

namespace App\Console\Commands;

use Illuminate\Console\Command;
use Illuminate\Support\Facades\Storage;

// Schedule it in routes/console.php (or Kernel): Schedule::command('backup:freshness')->dailyAt('08:00');
// Send the failure to a chat channel (Slack, Telegram) in addition to email.
class CheckBackupFreshness extends Command
{
    protected $signature = 'backup:freshness {--hours=24} {--min-mb=1}';
    protected $description = 'Fail loudly if the newest backup is old or tiny';

    public function handle(): int
    {
        $disk = Storage::disk('backups');
        $files = collect($disk->files())->map(fn ($f) => ['name' => $f, 'time' => $disk->lastModified($f), 'size' => $disk->size($f)])->sortByDesc('time');
        $latest = $files->first();

        if (! $latest) { $this->error('No backup files found'); return self::FAILURE; }
        $ageH = (time() - $latest['time']) / 3600;
        $sizeMb = $latest['size'] / 1048576;
        if ($ageH > (float) $this->option('hours') || $sizeMb < (float) $this->option('min-mb')) {
            $this->error(sprintf('Backup problem: %s is %.1f h old and %.2f MB', $latest['name'], $ageH, $sizeMb));
            return self::FAILURE; // hook this into your alert channel
        }
        $this->info('Backup looks fresh');
        return self::SUCCESS;
    }
}
