# Re-runs screen_books.py for each library every 30 minutes while any book downloader
# is running, then once more after the last one ends. Each run resumes from
# work\screen_<lib>.csv (pages already screened are skipped). PID in work\screen_loop.pid.
$root = 'N:\Claude Work\Garamont'
$py = (Get-Command python).Source
$libs = 'ufm', 'erara'
function AnyAlive {
  foreach ($l in $libs) {
    $f = "$root\work\harvest_$l.pid"
    if ((Test-Path $f) -and (Get-Process -Id ([int](Get-Content $f)) -ErrorAction SilentlyContinue)) { return $true }
  }
  return $false
}
do {
  $alive = AnyAlive
  foreach ($l in $libs) {
    if (Test-Path "$root\source\books\$l") {
      & $py -I -X utf8 "$root\scripts\screen_books.py" "$root\source\books\$l" --pages 30 --out "$root\work\screen_$l" *>> "$root\work\screen_$l.log"
    }
  }
  if ($alive) { Start-Sleep -Seconds 1800 }
} while ($alive)
