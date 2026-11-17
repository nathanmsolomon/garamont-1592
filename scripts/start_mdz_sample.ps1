# Starts (or resumes) mdz_sample.py, which downloads 6 sample pages of every MDZ candidate
# (work\mdz_candidates.json) into source\books\mdz, as a hidden, independent process
# (launched through WMI so it outlives the calling shell). Finished books are skipped.
#   powershell -File "N:\Claude Work\Garamont\scripts\start_mdz_sample.ps1"
# Stop:  Stop-Process -Id (Get-Content "N:\Claude Work\Garamont\work\mdz_sample.pid")
# Progress: work\mdz_sample_status.json and work\mdz_sample.log. About 23 s per book.
# Then screen:  python -I -X utf8 scripts/screen_books.py source/books/mdz --pages 6 --out work/screen_mdz
$root = 'N:\Claude Work\Garamont'
$py = 'C:\Users\natha.BABBAGE\AppData\Local\Python\pythoncore-3.14-64\python.exe'
# stderr goes to work\mdz_sample.err, so a crash leaves its traceback (the Nov 6 stop left none)
$r = Invoke-CimMethod -ClassName Win32_Process -MethodName Create -Arguments @{
    CommandLine = "cmd /c `"`"$py`" -I -X utf8 `"$root\scripts\mdz_sample.py`" 2>> `"$root\work\mdz_sample.err`" >nul`""; CurrentDirectory = $root }
$r.ProcessId | Set-Content "$root\work\mdz_sample.pid"
"mdz_sample.py started, PID $($r.ProcessId) (rc $($r.ReturnValue))"
