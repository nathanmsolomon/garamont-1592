# Starts every unattended Garamont job that is neither running nor finished. Safe to run at any
# time (e.g. after a reboot): a running job is left alone, a finished one is not restarted, and
# each job skips its own finished work.
#   powershell -NoProfile -ExecutionPolicy Bypass -File "N:\Claude Work\Garamont\scripts\resume_all.ps1"
# Jobs, in dependency order (each launched through WMI so it outlives this shell; stderr to work\<job>.err):
#   reharvest_v7.py fl|eg|br   finished when its log (work\reharvest_v7_<b>.log) ends with "finished"
#   pipeline_v7.py             finished when work\pipeline_v7_summary.json exists (it waits for the reharvests)
#   mdz_full.py                finished when work\mdz_full.log ends with "ALL BOOKS DONE"
#                              (its harvest step logs "phase 2 finished" into the same file)
$root = 'N:\Claude Work\Garamont'
$py = 'C:\Users\natha.BABBAGE\AppData\Local\Python\pythoncore-3.14-64\python.exe'
$procs = @(Get-CimInstance Win32_Process | Where-Object { $_.Name -match 'python' })
function Running($pattern) { [bool]($procs | Where-Object { $_.CommandLine -match $pattern }) }
function Finished($log) { (Test-Path $log) -and ((Get-Content $log -Tail 1) -match 'finished') }
function Launch($name, $argline) {
  $r = Invoke-CimMethod -ClassName Win32_Process -MethodName Create -Arguments @{
      CommandLine = "cmd /c `"`"$py`" -I -X utf8 $argline 2>> `"$root\work\$name.err`" >nul`""; CurrentDirectory = $root }
  "$name started (PID $($r.ProcessId))"
}
foreach ($b in 'fl', 'eg', 'br') {
  if (Running "reharvest_v7\.py`"? $b") { "reharvest_v7 $b running" }
  elseif (Finished "$root\work\reharvest_v7_$b.log") { "reharvest_v7 $b finished" }
  else { Launch "reharvest_v7_$b" "`"$root\scripts\reharvest_v7.py`" $b" }
}
if (Running 'pipeline_v7\.py') { 'pipeline_v7 running' }
elseif (Test-Path "$root\work\pipeline_v7_summary.json") { 'pipeline_v7 finished' }
else { Launch 'pipeline_v7' "`"$root\scripts\pipeline_v7.py`"" }
# floor3_cic_roman.py: Cicero roman rebuilt with the 3-impression floor, after pipeline_v7 (it waits);
# finished when work\floor3_cic_roman.log ends with "finished"
if (Running 'floor3_cic_roman\.py') { 'floor3_cic_roman running' }
elseif (Finished "$root\work\floor3_cic_roman.log") { 'floor3_cic_roman finished' }
else { Launch 'floor3_cic_roman' "`"$root\scripts\floor3_cic_roman.py`"" }
# pipeline_g.py: g bowl / J / j / h-spacing fixes, after floor3 (it waits); finished when
# work\pipeline_g_summary.json exists
if (Running 'pipeline_g\.py') { 'pipeline_g running' }
elseif (Test-Path "$root\work\pipeline_g_summary.json") { 'pipeline_g finished' }
else { Launch 'pipeline_g' "`"$root\scripts\pipeline_g.py`"" }
# reharvest_v8.py fl|eg|br: the three Frankfurt books with the deeper line band (0.45), from existing OCR;
# finished when work\reharvest_v8_<b>.log ends with "finished"
foreach ($b in 'fl', 'eg', 'br') {
  if (Running "reharvest_v8\.py`"? $b") { "reharvest_v8 $b running" }
  elseif (Finished "$root\work\reharvest_v8_$b.log") { "reharvest_v8 $b finished" }
  else { Launch "reharvest_v8_$b" "`"$root\scripts\reharvest_v8.py`" $b" }
}
# pipeline_v8.py: repack + rebuild all four faces after reharvest_v8 (it waits); finished when
# work\pipeline_v8_summary.json exists
if (Running 'pipeline_v8\.py') { 'pipeline_v8 running' }
elseif (Test-Path "$root\work\pipeline_v8_summary.json") { 'pipeline_v8 finished' }
else { Launch 'pipeline_v8' "`"$root\scripts\pipeline_v8.py`"" }

# pipeline_mdz1.py: first Munich letters into the Cicero fonts (Nov 18); finished when
# work\pipeline_mdz1_summary.json exists
if (Running 'pipeline_mdz1\.py') { 'pipeline_mdz1 running' }
elseif (Test-Path "$root\work\pipeline_mdz1_summary.json") { 'pipeline_mdz1 finished' }
else { Launch 'pipeline_mdz1' "`"$root\scripts\pipeline_mdz1.py`"" }
# pipeline_mdz2.py: second Munich supplement (Nov 24); finished when work\pipeline_mdz2_summary.json exists
if (Running 'pipeline_mdz2\.py') { 'pipeline_mdz2 running' }
elseif (Test-Path "$root\work\pipeline_mdz2_summary.json") { 'pipeline_mdz2 finished' }
else { Launch 'pipeline_mdz2' "`"$root\scripts\pipeline_mdz2.py`"" }
# mdz_full.py runs as two workers since Nov 17 (batched Kraken); each is finished when the log holds "WORKER <k> DONE"
# STOPPED Dec 11 2026 (user: "Yes, stop it"): the books gave no usable new letter after Nov 24; the plates fill the gaps.
# Remove "@()" -> "0, 1" to resume; the harvest restarts where it left off.
foreach ($w in @()) {
  if (Running "mdz_full\.py`"? --workers 2 --worker $w") { "mdz_full worker $w running" }
  elseif ((Test-Path "$root\work\mdz_full.log") -and (Select-String -Path "$root\work\mdz_full.log" -Pattern "WORKER $w DONE" -Quiet)) { "mdz_full worker $w finished" }
  else { Launch "mdz_full_w$w" "`"$root\scripts\mdz_full.py`" --workers 2 --worker $w" }
}
# rich_test.py: Cicero roman built with the books also helping thinly attested letters (Dec 10 2026, a test;
# same pipeline as the shipped fonts: letter checks + SDF; writes only work/_rich_test, proofs/rich_test); finished when
# work\_rich_test\summary.json exists
if (Running 'rich_test\.py') { 'rich_test running' }
elseif (Test-Path "$root\work\_rich_test\summary.json") { 'rich_test finished' }
else { Launch 'rich_test' "`"$root\scripts\rich_test.py`"" }
