# Starts reharvest_v7.py for each book (fl, eg, br) as hidden, independent processes
# (launched through WMI, so they outlive the calling shell). Restartable: finished pages are skipped.
#   powershell -File "N:\Claude Work\Garamont\scripts\start_reharvest_v7.ps1"
# PIDs (cmd wrappers; stop the python child too): work\reharvest_v7_<book>.pid
# Progress: work\reharvest_v7_<book>.log; errors: work\reharvest_v7_<book>.err
$root = 'N:\Claude Work\Garamont'
$py = 'C:\Users\natha.BABBAGE\AppData\Local\Python\pythoncore-3.14-64\python.exe'
foreach ($b in 'fl', 'eg', 'br') {
  $r = Invoke-CimMethod -ClassName Win32_Process -MethodName Create -Arguments @{
      CommandLine = "cmd /c `"`"$py`" -I -X utf8 `"$root\scripts\reharvest_v7.py`" $b 2>> `"$root\work\reharvest_v7_$b.err`" >nul`""; CurrentDirectory = $root }
  $r.ProcessId | Set-Content "$root\work\reharvest_v7_$b.pid"
  "reharvest_v7 $b started, PID $($r.ProcessId) (rc $($r.ReturnValue))"
}
