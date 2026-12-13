# Colonization Casual: Updater
# Holt die neueste feste Version (Tag casual-v...) von GitHub, ersetzt den
# Mod-Ordner und behaelt die vorige Version als Sicherung.
# Aufruf ueber Casual-Update.bat. Optional: -Version 0.8 fuer eine bestimmte Version.
param(
	[string]$ModDir,
	[string]$Version = ""
)

$ErrorActionPreference = "Stop"
$Repo = "cptwajo/but-the-people"
$ModName = "ButThePeople"

function Write-Step([string]$sText) { Write-Host ""; Write-Host "== $sText" -ForegroundColor Cyan }
function Stop-Update([string]$sText) {
	Write-Host ""
	Write-Host "FEHLER: $sText" -ForegroundColor Red
	Write-Host ""
	Read-Host "Enter zum Beenden"
	exit 1
}
function Get-VersionKey([string]$sTag) {
	$s = $sTag -replace '^(casual-|ButThePeople-)?v', ''
	if ($s -notmatch '\.') { $s += ".0" }
	try { return [version]$s } catch { return [version]"0.0" }
}

try {
	[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12

	if (-not $ModDir) { Stop-Update "Bitte ueber Casual-Update.bat starten." }
	$ModDir = (Resolve-Path $ModDir).Path.TrimEnd('\')
	$ModsDir = Split-Path $ModDir -Parent
	$GameDir = Split-Path $ModsDir -Parent
	$Exe = Join-Path $GameDir "Colonization.exe"

	Write-Host "Colonization Casual - Update" -ForegroundColor Yellow
	Write-Host "Mod-Ordner: $ModDir"

	if ((Split-Path $ModDir -Leaf) -ne $ModName) { Stop-Update "Der Mod-Ordner muss '$ModName' heissen." }
	if (-not (Test-Path $Exe)) { Stop-Update "Colonization.exe nicht gefunden. Der Mod-Ordner muss in ...\Colonization\Mods liegen." }
	if (Test-Path (Join-Path $ModDir ".git")) { Stop-Update "Das ist ein Entwickler-Ordner (Git). Hier kein automatisches Update." }

	$VersionFile = Join-Path $ModDir "casual-version.txt"
	$Installed = "unbekannt"
	if (Test-Path $VersionFile) { $Installed = (Get-Content $VersionFile -TotalCount 1).Trim() }
	Write-Host "Installiert: $Installed"

	Write-Step "Suche Versionen auf GitHub"
	$aReleases = Invoke-RestMethod -Uri "https://api.github.com/repos/$Repo/releases?per_page=100" -Headers @{ "User-Agent" = "Colonization-Casual-Updater" }
	$aVersions = @()
	foreach ($r in $aReleases) {
		if ($r.tag_name -notlike "casual-v*") { continue }
		$a = $r.assets | Where-Object { $_.name -eq "ButThePeople-$($r.tag_name).zip" } | Select-Object -First 1
		if ($a) { $aVersions += [pscustomobject]@{ Tag = $r.tag_name; Key = (Get-VersionKey $r.tag_name); Url = $a.browser_download_url; Size = $a.size } }
	}
	if ($aVersions.Count -eq 0) { Stop-Update "Keine feste Version auf GitHub gefunden." }
	$aVersions = $aVersions | Sort-Object Key -Descending
	Write-Host ("Verfuegbar: " + (($aVersions | ForEach-Object { $_.Tag }) -join ", "))

	if ($Version) {
		$Target = $aVersions | Where-Object { $_.Tag -eq "casual-v$($Version -replace '^casual-v','')" } | Select-Object -First 1
		if (-not $Target) { Stop-Update "Version '$Version' nicht gefunden." }
	} else {
		$Target = $aVersions[0]
	}
	Write-Host "Ziel:        $($Target.Tag)"

	if ($Installed -eq $Target.Tag) {
		Write-Host ""
		Write-Host "Du hast schon $($Target.Tag). Kein Update noetig." -ForegroundColor Green
	} else {
		if (Get-Process -Name Colonization -ErrorAction SilentlyContinue) { Stop-Update "Colonization laeuft noch. Bitte erst beenden." }

		$Drive = (Get-Item $ModsDir).PSDrive
		$iNeed = [long]$Target.Size * 3
		if ($Drive -and $Drive.Free -lt $iNeed) { Stop-Update ("Zu wenig Platz: frei {0:N1} GB, noetig etwa {1:N1} GB." -f ($Drive.Free/1GB), ($iNeed/1GB)) }

		$Answer = Read-Host "Auf $($Target.Tag) aktualisieren? (J/N)"
		if ($Answer -notmatch '^[JjYy]') { Write-Host "Abgebrochen."; exit 0 }

		$Zip = Join-Path $ModsDir "ButThePeople-$($Target.Tag).zip"
		$NewDir = Join-Path $ModsDir "ButThePeople-neu"
		if (Test-Path $NewDir) { Remove-Item $NewDir -Recurse -Force }

		Write-Step ("Lade {0} ({1:N0} MB)" -f $Target.Tag, ($Target.Size/1MB))
		$bDone = $false
		try {
			Import-Module BitsTransfer -ErrorAction Stop
			Start-BitsTransfer -Source $Target.Url -Destination $Zip -DisplayName "Colonization Casual $($Target.Tag)" -ErrorAction Stop
			$bDone = $true
		} catch {
			Write-Host "BITS nicht verfuegbar, lade direkt (ohne Fortschrittsanzeige) ..."
		}
		if (-not $bDone) {
			$ProgressPreference = 'SilentlyContinue'
			Invoke-WebRequest -Uri $Target.Url -OutFile $Zip -UseBasicParsing
		}
		if ((Get-Item $Zip).Length -ne $Target.Size) { Remove-Item $Zip -Force; Stop-Update "Download unvollstaendig. Bitte noch einmal starten." }

		Write-Step "Entpacke (dauert ein paar Minuten)"
		Add-Type -AssemblyName System.IO.Compression.FileSystem
		[System.IO.Compression.ZipFile]::ExtractToDirectory($Zip, $NewDir)
		if (-not (Test-Path (Join-Path $NewDir "Assets\CvGameCoreDLL.dll"))) { Stop-Update "Das Paket ist unvollstaendig (CvGameCoreDLL.dll fehlt)." }
		if (-not (Test-Path (Join-Path $NewDir "casual-version.txt"))) { Set-Content -Path (Join-Path $NewDir "casual-version.txt") -Value $Target.Tag -Encoding ascii }

		Write-Step "Tausche den Mod-Ordner"
		$OldName = "ButThePeople-alt"
		if ($Installed -like "casual-v*") { $OldName = "ButThePeople-" + ($Installed -replace '^casual-', '') }
		$OldDir = Join-Path $ModsDir $OldName
		if (Test-Path $OldDir) { $OldDir = Join-Path $ModsDir ($OldName + "-" + (Get-Date -Format "yyyyMMdd-HHmm")) }
		Rename-Item -Path $ModDir -NewName (Split-Path $OldDir -Leaf)
		Rename-Item -Path $NewDir -NewName $ModName
		Remove-Item $Zip -Force
		Write-Host "Alte Version gesichert als: $(Split-Path $OldDir -Leaf)"

		# Nur Sicherungen, die dieser Updater angelegt hat, und nur die neueste behalten.
		$aBackups = Get-ChildItem $ModsDir -Directory | Where-Object { $_.Name -like "ButThePeople-v*" -and (Test-Path (Join-Path $_.FullName "casual-version.txt")) } | Sort-Object { Get-VersionKey $_.Name } -Descending
		foreach ($b in ($aBackups | Select-Object -Skip 1)) {
			Write-Host "Entferne alte Sicherung: $($b.Name)"
			Remove-Item $b.FullName -Recurse -Force
		}

		Write-Step "Kopiere Hilfs-DLLs neben Colonization.exe (wie setup.bat)"
		Copy-Item (Join-Path $ModDir "Copy to Colonization.exe\*.dll") $GameDir -Force

		Write-Host ""
		Write-Host "Fertig: $($Target.Tag) ist installiert." -ForegroundColor Green
	}

	$Answer = Read-Host "Colonization jetzt starten? (J/N)"
	if ($Answer -match '^[JjYy]') {
		Start-Process -FilePath $Exe -WorkingDirectory $GameDir -ArgumentList "mod=`"$ModName`""
		Write-Host "Startet ... Falls ohne Mod: im Hauptmenue Erweitert -> Mod laden -> ButThePeople."
		Start-Sleep -Seconds 4
	}
} catch {
	Stop-Update $_.Exception.Message
}
