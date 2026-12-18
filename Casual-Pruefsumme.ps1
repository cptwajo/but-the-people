# Colonization Casual: Pruefsumme dieser Installation (fuer Mehrspieler-Partien)
#
# Bildet einen SHA256 ueber alles, was im Spiel gleich sein muss:
#   ButThePeople.ini, Assets\CvGameCoreDLL.dll, Assets\XML\**, Assets\Python\** (ohne *.pyc, __pycache__), PrivateMaps\**
# Reihenfolge: relativer Pfad (Schraegstriche, ordinal ohne Gross/Klein sortiert); je Datei gehen
# Pfad und Inhalt in die Summe. Git-Hilfsdateien (.gitattributes, .gitignore, .editorconfig) zaehlen
# nicht, sie fehlen in den Paketen.
# Zeilenenden: Git legt Textdateien je nach Rechner (core.autocrlf) mit CRLF oder LF ab. Bei
# *.xml, *.py, *.txt, *.ini, *.bat, *.ColonizationWBSave wird darum CRLF vor dem Rechnen zu LF.
# Nur lesen, kein Netz. Aufruf ueber Casual-Pruefsumme.bat im Mod-Ordner.
# Windows PowerShell 5.1. Die Datei bleibt ASCII, Umlaute kommen ueber [char].

$ErrorActionPreference = "Stop"

$ue = [char]0x00FC
$dash = [char]0x2013

$ModDir = (Resolve-Path $PSScriptRoot).Path.TrimEnd([char]92)
$TextExt = @(".xml", ".py", ".txt", ".ini", ".bat", ".colonizationwbsave")
$Latin1 = [System.Text.Encoding]::GetEncoding(28591)
$Utf8 = New-Object System.Text.UTF8Encoding($false)

function Get-RelPath([string]$sFull) {
	return $sFull.Substring($ModDir.Length + 1).Replace('\', '/')
}

$aFiles = New-Object System.Collections.Generic.List[string]
$sDll = Join-Path $ModDir "Assets\CvGameCoreDLL.dll"
if (Test-Path -LiteralPath $sDll) {
	$aFiles.Add($sDll)
} else {
	Write-Host "WARNUNG: Assets\CvGameCoreDLL.dll fehlt." -ForegroundColor Red
}
$sIni = Join-Path $ModDir "ButThePeople.ini"
if (Test-Path -LiteralPath $sIni) {
	$aFiles.Add($sIni)
} else {
	Write-Host "WARNUNG: ButThePeople.ini fehlt." -ForegroundColor Red
}
foreach ($sSub in @("Assets\XML", "Assets\Python", "PrivateMaps")) {
	$sDir = Join-Path $ModDir $sSub
	if (-not (Test-Path -LiteralPath $sDir)) {
		Write-Host "WARNUNG: Ordner $sSub fehlt." -ForegroundColor Red
		continue
	}
	foreach ($f in (Get-ChildItem -LiteralPath $sDir -Recurse -File)) {
		if ($f.Extension -ieq ".pyc") { continue }
		if ($f.FullName -match '\\__pycache__\\') { continue }
		if ($f.Name -ieq ".gitattributes" -or $f.Name -ieq ".gitignore" -or $f.Name -ieq ".editorconfig") { continue }
		$aFiles.Add($f.FullName)
	}
}

$aRel = New-Object 'System.Collections.Generic.List[string]'
$map = @{}
foreach ($s in $aFiles) {
	$r = Get-RelPath $s
	$aRel.Add($r)
	$map[$r] = $s
}
$arr = $aRel.ToArray()
[Array]::Sort($arr, [StringComparer]::OrdinalIgnoreCase)

$sha = [System.Security.Cryptography.SHA256]::Create()
$aZero = [byte[]]@(0)
foreach ($r in $arr) {
	$aBytes = [System.IO.File]::ReadAllBytes($map[$r])
	if ($TextExt -contains ([System.IO.Path]::GetExtension($r).ToLowerInvariant())) {
		$aBytes = $Latin1.GetBytes($Latin1.GetString($aBytes).Replace("`r`n", "`n"))
	}
	$aPath = $Utf8.GetBytes($r)
	$aLen = $Utf8.GetBytes([string]$aBytes.Length)
	[void]$sha.TransformBlock($aPath, 0, $aPath.Length, $null, 0)
	[void]$sha.TransformBlock($aZero, 0, 1, $null, 0)
	[void]$sha.TransformBlock($aLen, 0, $aLen.Length, $null, 0)
	[void]$sha.TransformBlock($aZero, 0, 1, $null, 0)
	if ($aBytes.Length -gt 0) {
		[void]$sha.TransformBlock($aBytes, 0, $aBytes.Length, $null, 0)
	}
}
[void]$sha.TransformFinalBlock([byte[]]@(), 0, 0)
$sHex = (($sha.Hash | ForEach-Object { $_.ToString("X2") }) -join "")
$sShort = $sHex.Substring(0, 8)

$sBuild = ""
$sVersionH = Join-Path $ModDir "Project Files\DLLSources\CasualVersion.h"
if (Test-Path -LiteralPath $sVersionH) {
	$m = Select-String -LiteralPath $sVersionH -Pattern '#define\s+CASUAL_DLL_BUILD\s+(\d+)' | Select-Object -First 1
	if ($m) { $sBuild = $m.Matches[0].Groups[1].Value }
}

Write-Host ""
Write-Host "Colonization Casual - Pr$($ue)fsumme" -ForegroundColor Yellow
Write-Host "Mod-Ordner: $ModDir"
Write-Host "Dateien:    $($arr.Length)"
Write-Host ""
Write-Host "  ============================================" -ForegroundColor Cyan
Write-Host "    Pr$($ue)fsumme dieser Installation:   " -NoNewline
Write-Host " $(($sShort.ToCharArray()) -join ' ') " -ForegroundColor Black -BackgroundColor Yellow
Write-Host "  ============================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Pr$($ue)fsumme dieser Installation: $sShort $dash muss bei allen vier Rechnern gleich sein" -ForegroundColor Green
if ($sBuild -ne "") {
	Write-Host "DLL-Build laut Quelltext (CasualVersion.h): $sBuild"
}
Write-Host ""
