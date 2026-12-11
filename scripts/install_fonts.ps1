# Install (or update) the 16 Garamont TrueType fonts for the current Windows user.
# TrueType, not the .otf: Word shows CFF fonts as Calibri. Per-user folder on C: (registrations of fonts on N: do not
# load at sign-in). Run in a normal PowerShell, not from inside the Claude app (it sees a private copy of the
# folder and registry). A font a program has open cannot be replaced: close Word etc. and run again.
$ErrorActionPreference = 'Stop'
$src = Join-Path $PSScriptRoot '..\fonts\ttf'
$dst = Join-Path $env:LOCALAPPDATA 'Microsoft\Windows\Fonts'
$reg = 'HKCU:\Software\Microsoft\Windows NT\CurrentVersion\Fonts'
New-Item -ItemType Directory -Force $dst | Out-Null
Add-Type -AssemblyName PresentationCore
$ok = 0; $same = 0; $fail = @()
foreach ($f in Get-ChildItem $src -Filter 'Garamont1592*.ttf') {
    $target = Join-Path $dst $f.Name
    $name = ([Windows.Media.GlyphTypeface]::new([uri]$f.FullName)).Win32FamilyNames['en-US']
    $face = ([Windows.Media.GlyphTypeface]::new([uri]$f.FullName)).Win32FaceNames['en-US']
    $full = "$name $face".Replace(' Regular', '')
    if ((Test-Path $target) -and ((Get-FileHash $target).Hash -eq (Get-FileHash $f.FullName).Hash)) { $same++ }
    else {
        try { Copy-Item $f.FullName $target -Force; $ok++ } catch { $fail += $f.Name; continue }
    }
    # one registry entry per file: drop any older entry pointing at this file under another name
    (Get-Item $reg).Property | Where-Object { (Get-ItemPropertyValue $reg $_) -like "*\$($f.Name)" -and $_ -ne "$full (TrueType)" } |
        ForEach-Object { Remove-ItemProperty $reg $_ }
    Set-ItemProperty $reg "$full (TrueType)" $target
}
Add-Type -Namespace W -Name U -MemberDefinition '[DllImport("user32.dll")] public static extern int SendMessageTimeout(IntPtr h, uint m, IntPtr w, IntPtr l, uint f, uint t, out IntPtr r);'
$r = [IntPtr]::Zero; [W.U]::SendMessageTimeout([IntPtr]0xffff, 0x1D, [IntPtr]::Zero, [IntPtr]::Zero, 2, 2000, [ref]$r) | Out-Null
"Garamont fonts: $ok updated, $same already current, $($fail.Count) in use (not replaced): $($fail -join ', ')"
Get-ChildItem $dst -Filter 'Garamont1592*.ttf' | ForEach-Object {
    $s = Join-Path $src $_.Name
    if ((Get-FileHash $_.FullName).Hash -eq (Get-FileHash $s).Hash) { "  current  $($_.Name)" } else { "  OLD      $($_.Name)" }
}
