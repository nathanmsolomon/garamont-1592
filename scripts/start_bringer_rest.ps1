# Starts (or resumes) bringer_rest.py, which reads and harvests the Bringer 1613 pages that
# overnight.py skipped, as a hidden, independent process (launched through WMI, like
# Ligature OCR\start_rerun_v6.ps1, so it outlives the calling shell). Safe to run again.
#   powershell -File "N:\Claude Work\Garamont\scripts\start_bringer_rest.ps1"
# Stop:  Stop-Process -Id (Get-Content "N:\Claude Work\Garamont\work\bringer_rest.pid")
# Progress: work\bringer_rest_status.json and work\bringer_rest.log.
$root = 'N:\Claude Work\Garamont'
$py = 'C:\Users\natha.BABBAGE\AppData\Local\Python\pythoncore-3.14-64\python.exe'
$r = Invoke-CimMethod -ClassName Win32_Process -MethodName Create -Arguments @{
    CommandLine = "`"$py`" -I -X utf8 `"$root\scripts\bringer_rest.py`""; CurrentDirectory = $root }
$r.ProcessId | Set-Content "$root\work\bringer_rest.pid"
"bringer_rest.py started, PID $($r.ProcessId) (rc $($r.ReturnValue))"
