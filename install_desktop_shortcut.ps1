$backend = Join-Path $PSScriptRoot "backend"
$uv = (Get-Command uv -ErrorAction SilentlyContinue).Source
if (-not $uv) {
    throw "uv is not installed. Install uv, then run this script again."
}

$desktop = [Environment]::GetFolderPath("Desktop")
$shortcutPath = Join-Path $desktop "Hireline.lnk"
$shell = New-Object -ComObject WScript.Shell
$shortcut = $shell.CreateShortcut($shortcutPath)
$shortcut.TargetPath = $uv
$shortcut.Arguments = "run python hireline_desktop.py"
$shortcut.WorkingDirectory = $backend
$shortcut.WindowStyle = 7
$shortcut.Description = "Hireline"
$shortcut.Save()
Write-Output "Created $shortcutPath"
