# Colonization Casual: Git-Ordner und Spielpaket tauschen (nur fuer den Entwickler-Rechner)
#
# Partie:       Mods\ButThePeople (Git)  -> Mods\ButThePeople-dev
#               Paket der neuesten festen Version -> Mods\ButThePeople
# Entwicklung:  Mods\ButThePeople (Paket) -> Mods\ButThePeople-paket (fuer das naechste Mal)
#               Mods\ButThePeople-dev     -> Mods\ButThePeople
#
# Aufruf ueber Casual-Tausch.bat. Ohne -Mode wird umgeschaltet.
param(
	[string]$ModsDir,
	[ValidateSet("", "Partie", "Entwicklung", "Status")]
	[string]$Mode = "",
	[string]$Version = ""
)

$ErrorActionPreference = "Stop"
$Repo = "cptwajo/but-the-people"

function Write-Step([string]$sText) { Write-Host ""; Write-Host "== $sText" -ForegroundColor Cyan }
function Stop-Swap([string]$sText) {
	Write-Host ""
	Write-Host "FEHLER: $sText" -ForegroundColor Red
	Write-Host ""
	Read-Host "Enter zum Beenden"
	exit 1
}
function Get-PackageVersion([string]$sDir) {
	$f = Join-Path $sDir "casual-version.txt"
	if (Test-Path $f) { return (Get-Content $f -TotalCount 1).Trim() }
	return ""
}
function Get-VersionKey([string]$sTag) {
	$s = $sTag -replace '^casual-v', ''
	if ($s -notmatch '\.') { $s += ".0" }
	try { return [version]$s } catch { return [version]"0.0" }
}
function Rename-Checked([string]$sFrom, [string]$sToName) {
	try {
		Rename-Item -Path $sFrom -NewName $sToName
	} catch {
		Stop-Swap ("Umbenennen von '" + (Split-Path $sFrom -Leaf) + "' ging nicht. Ist eine Datei daraus offen (Editor, Explorer, Konsole, Claude)? Schliessen und noch einmal starten.")
	}
}

try {
	[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
	if (-not $ModsDir) { Stop-Swap "Bitte ueber Casual-Tausch.bat starten." }
	$ModsDir = (Resolve-Path $ModsDir).Path.TrimEnd('\')
	$GameDir = Split-Path $ModsDir -Parent
	$Live = Join-Path $ModsDir "ButThePeople"
	$Dev = Join-Path $ModsDir "ButThePeople-dev"
	$Kept = Join-Path $ModsDir "ButThePeople-paket"

	if (-not (Test-Path (Join-Path $GameDir "Colonization.exe"))) { Stop-Swap "Colonization.exe nicht gefunden neben $ModsDir." }

	$bLiveIsGit = Test-Path (Join-Path $Live ".git")
	$bDevIsGit = Test-Path (Join-Path $Dev ".git")

	Write-Host "Colonization Casual - Ordner tauschen" -ForegroundColor Yellow
	if ($bLiveIsGit) { $sState = "Entwicklung (Git-Ordner aktiv)" }
	elseif ($bDevIsGit) { $sState = "Partie (Paket " + (Get-PackageVersion $Live) + " aktiv)" }
	else { Stop-Swap "Kein Git-Ordner gefunden, weder ButThePeople noch ButThePeople-dev." }
	Write-Host "Jetzt: $sState"
	if ((Test-Path $Kept)) { Write-Host ("Bereit liegt: Paket " + (Get-PackageVersion $Kept)) }

	if ($Mode -eq "Status") { Read-Host "Enter zum Beenden"; exit 0 }
	if ($Mode -eq "") { if ($bLiveIsGit) { $Mode = "Partie" } else { $Mode = "Entwicklung" } }

	if (($Mode -eq "Partie" -and -not $bLiveIsGit) -or ($Mode -eq "Entwicklung" -and $bLiveIsGit)) {
		Write-Host "Schon im Modus $Mode. Nichts zu tun." -ForegroundColor Green
		Read-Host "Enter zum Beenden"; exit 0
	}
	if (Get-Process -Name Colonization -ErrorAction SilentlyContinue) { Stop-Swap "Colonization laeuft noch. Bitte erst beenden." }

	if ($Mode -eq "Entwicklung") {
		Write-Step "Zurueck zum Git-Ordner"
		if (Test-Path $Kept) { Remove-Item $Kept -Recurse -Force }
		Rename-Checked $Live (Split-Path $Kept -Leaf)
		Rename-Checked $Dev "ButThePeople"
		Write-Host "Fertig: Git-Ordner ist wieder Mods\ButThePeople. Paket liegt als ButThePeople-paket bereit." -ForegroundColor Green
		Read-Host "Enter zum Beenden"; exit 0
	}

	# Modus Partie: passende feste Version bestimmen
	Write-Step "Suche Versionen auf GitHub"
	$aReleases = Invoke-RestMethod -Uri "https://api.github.com/repos/$Repo/releases?per_page=100" -Headers @{ "User-Agent" = "Colonization-Casual-Swap" }
	$aVersions = @()
	foreach ($r in $aReleases) {
		if ($r.tag_name -notlike "casual-v*") { continue }
		$a = $r.assets | Where-Object { $_.name -eq "ButThePeople-$($r.tag_name).zip" } | Select-Object -First 1
		if ($a) { $aVersions += [pscustomobject]@{ Tag = $r.tag_name; Key = (Get-VersionKey $r.tag_name); Url = $a.browser_download_url; Size = $a.size } }
	}
	if ($aVersions.Count -eq 0) { Stop-Swap "Keine feste Version auf GitHub gefunden." }
	$aVersions = @($aVersions | Sort-Object Key -Descending)
	if ($Version) {
		$Target = $aVersions | Where-Object { $_.Tag -eq "casual-v$($Version -replace '^casual-v','')" } | Select-Object -First 1
		if (-not $Target) { Stop-Swap "Version '$Version' nicht gefunden." }
	} else { $Target = $aVersions[0] }
	Write-Host "Fuer die Partie: $($Target.Tag)"

	$NewDir = Join-Path $ModsDir "ButThePeople-neu"
	if ((Test-Path $Kept) -and ((Get-PackageVersion $Kept) -eq $Target.Tag)) {
		Write-Host "Paket $($Target.Tag) liegt schon bereit, kein Download noetig."
		$Source = $Kept
	} else {
		$Drive = (Get-Item $ModsDir).PSDrive
		$iNeed = [long]$Target.Size * 3
		if ($Drive -and $Drive.Free -lt $iNeed) { Stop-Swap ("Zu wenig Platz: frei {0:N1} GB, noetig etwa {1:N1} GB." -f ($Drive.Free/1GB), ($iNeed/1GB)) }
		$Zip = Join-Path $ModsDir "ButThePeople-$($Target.Tag).zip"
		if (Test-Path $NewDir) { Remove-Item $NewDir -Recurse -Force }
		Write-Step ("Lade {0} ({1:N0} MB)" -f $Target.Tag, ($Target.Size/1MB))
		$bDone = $false
		try {
			Import-Module BitsTransfer -ErrorAction Stop
			Start-BitsTransfer -Source $Target.Url -Destination $Zip -DisplayName "Colonization Casual $($Target.Tag)" -ErrorAction Stop
			$bDone = $true
		} catch { Write-Host "BITS nicht verfuegbar, lade direkt ..." }
		if (-not $bDone) { $ProgressPreference = 'SilentlyContinue'; Invoke-WebRequest -Uri $Target.Url -OutFile $Zip -UseBasicParsing }
		if ((Get-Item $Zip).Length -ne $Target.Size) { Remove-Item $Zip -Force; Stop-Swap "Download unvollstaendig. Bitte noch einmal starten." }
		Write-Step "Entpacke"
		Add-Type -AssemblyName System.IO.Compression.FileSystem
		[System.IO.Compression.ZipFile]::ExtractToDirectory($Zip, $NewDir)
		Remove-Item $Zip -Force
		if (-not (Test-Path (Join-Path $NewDir "Assets\CvGameCoreDLL.dll"))) { Stop-Swap "Das Paket ist unvollstaendig (CvGameCoreDLL.dll fehlt)." }
		if (-not (Test-Path (Join-Path $NewDir "casual-version.txt"))) { Set-Content -Path (Join-Path $NewDir "casual-version.txt") -Value $Target.Tag -Encoding ascii }
		if (Test-Path $Kept) { Remove-Item $Kept -Recurse -Force }
		$Source = $NewDir
	}

	Write-Step "Tausche die Ordner"
	if (Test-Path $Dev) { Stop-Swap "ButThePeople-dev gibt es schon, aber ohne Git. Bitte von Hand pruefen." }
	Rename-Checked $Live "ButThePeople-dev"
	Rename-Checked $Source "ButThePeople"
	Copy-Item (Join-Path $Live "Copy to Colonization.exe\*.dll") $GameDir -Force
	Write-Host ""
	Write-Host "Fertig: Partie-Modus mit $($Target.Tag). Git-Ordner liegt als ButThePeople-dev." -ForegroundColor Green
	Write-Host "Zurueck: Casual-Tausch.bat in ButThePeople-dev\Project Files\casual-tools noch einmal starten."
	Read-Host "Enter zum Beenden"
} catch {
	Stop-Swap $_.Exception.Message
}
