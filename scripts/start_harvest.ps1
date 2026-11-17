# Starts harvest_ufm.py for one library as an independent hidden process (it keeps
# running after the Claude session ends) and records its process ID.
#   powershell -File start_harvest.ps1            # UB Frankfurt (work\harvest_ufm.pid)
#   powershell -File start_harvest.ps1 -Lib erara # e-rara      (work\harvest_erara.pid)
# Stop one with:  Stop-Process -Id (Get-Content "N:\Claude Work\Garamont\work\harvest_<lib>.pid")
# Restarting is safe: pages already downloaded are skipped. After a power cut, run this
# for each library, then screen_loop.ps1.
param([string]$Lib = 'ufm')
$root = 'N:\Claude Work\Garamont'
$py = (Get-Command python).Source
$p = Start-Process -FilePath $py -WindowStyle Hidden -PassThru -WorkingDirectory $root `
  -ArgumentList @('-I', '-X', 'utf8', "`"$root\scripts\harvest_ufm.py`"", "`"$root\work\${Lib}_candidates.json`"", '--lib', $Lib, '--cap-gb', '120', '--min-free-gb', '60') `
  -RedirectStandardOutput "$root\work\harvest_$Lib.out" -RedirectStandardError "$root\work\harvest_$Lib.err"
$p.Id | Set-Content "$root\work\harvest_$Lib.pid"
"started harvest_ufm.py --lib $Lib, PID $($p.Id)"
