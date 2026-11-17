# Starts the v6 book-merge builds (run_size.py configs/v6/<face>.json --reuse) as
# independent hidden processes (they keep running after the Claude session ends).
#   powershell -File start_v6.ps1                          # all four faces
#   powershell -File start_v6.ps1 -Faces sa_italic,cic_italic
# Output: work\run_<face>_v6.log (stdout) and .err; PIDs in work\run_<face>_v6.pid.
# Stop one with:  Stop-Process -Id (Get-Content "N:\Claude Work\Garamont\work\run_<face>_v6.pid")
# Python is pinned: the PowerShell profile activates miniconda, which has no numpy.
param([string[]]$Faces = @('cic_italic', 'sa_italic', 'cic_roman', 'sa_roman'))
$Faces = $Faces -split ','   # -File passes "a,b" as one string
$root = 'N:\Claude Work\Garamont'
$py = 'C:\Users\natha.BABBAGE\AppData\Local\Python\pythoncore-3.14-64\python.exe'
foreach ($f in $Faces) {
  $p = Start-Process -FilePath $py -WindowStyle Hidden -PassThru -WorkingDirectory $root `
    -ArgumentList @('-I', '-X', 'utf8', 'scripts/run_size.py', "configs/v6/$f.json", '--reuse') `
    -RedirectStandardOutput "$root\work\run_${f}_v6.log" -RedirectStandardError "$root\work\run_${f}_v6.err"
  $p.Id | Set-Content "$root\work\run_${f}_v6.pid"
  "started $f, PID $($p.Id)"
}
