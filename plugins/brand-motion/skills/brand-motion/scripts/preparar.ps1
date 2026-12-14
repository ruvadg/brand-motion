# brand-motion - preparador para Windows. No necesita Python: lo busca y, si falta, lo instala.
#
# Uso:  powershell -NoProfile -ExecutionPolicy Bypass -File "RUTA\scripts\preparar.ps1" [-SoloPython] [-Forzar]
#
# 1. Busca un Python 3.9 o superior ya instalado.
# 2. Si no hay, baja el Python oficial portatil de python.org (sin instalador y sin permisos de
#    administrador), comprueba su suma SHA-256 y su firma digital, y lo deja en ~/.brand-motion/python.
# 3. Guarda la ruta en ~/.brand-motion/python.txt e imprime  PYTHON=<ruta>.
# 4. Corre "bm.py instalar --si" para el resto (Node, FFmpeg, HyperFrames, Chrome). -SoloPython lo evita.
#
# -Forzar ignora los Python del sistema e instala el portatil (sirve para probar).
# Este archivo va sin acentos a proposito: Windows PowerShell 5.1 los lee mal sin BOM.
param([switch]$SoloPython, [switch]$Forzar)

$ErrorActionPreference = "Stop"
$ProgressPreference = "SilentlyContinue"

$PY_VERSION = "3.13.17"
$SUMAS = @{
    amd64 = "9e35319bffedab8b36ad44d8f377cb4f1733bcec257a0b6d04d94f01486ddb38"
    arm64 = "7b58787a047b400edbfcb539aa3cdb4e2ed77bf0f22cae42b7c01cedd7dd6614"
}

$Base = if ($env:BRAND_MOTION_HOME) { $env:BRAND_MOTION_HOME } else { Join-Path $HOME ".brand-motion" }
$Dest = Join-Path $Base "python"
$Nota = Join-Path $Base "python.txt"
$Aqui = Split-Path -Parent $MyInvocation.MyCommand.Path

function Test-Python([string]$Exe, [string]$Previo = "") {
    # Devuelve la ruta del interprete si $Exe es un Python 3.9+; si no, $null.
    # El "python" de la Microsoft Store (un atajo vacio) falla aqui y se descarta.
    if (-not $Exe) { return $null }
    try {
        $psi = New-Object System.Diagnostics.ProcessStartInfo
        $psi.FileName = $Exe
        $psi.Arguments = ($Previo + ' -c "import sys;print(sys.version_info[0]*100+sys.version_info[1]);print(sys.executable)"').Trim()
        $psi.UseShellExecute = $false
        $psi.RedirectStandardOutput = $true
        $psi.RedirectStandardError = $true
        $psi.CreateNoWindow = $true
        $p = [System.Diagnostics.Process]::Start($psi)
        $salida = $p.StandardOutput.ReadToEnd()
        [void]$p.StandardError.ReadToEnd()
        if (-not $p.WaitForExit(20000)) { try { $p.Kill() } catch {}; return $null }
        if ($p.ExitCode -ne 0) { return $null }
        $lineas = @($salida -split "`r?`n" | Where-Object { $_.Trim() })
        if ($lineas.Count -lt 2) { return $null }
        if ($lineas[0].Trim() -notmatch '^\d+$') { return $null }
        if ([int]$lineas[0].Trim() -lt 309) { return $null }
        $ruta = $lineas[1].Trim()
        if (Test-Path -LiteralPath $ruta) { return $ruta }
    } catch {}
    return $null
}

function Find-Python {
    $local = Join-Path $Dest "python.exe"
    if (-not $Forzar) {
        if (Test-Path -LiteralPath $Nota) {
            $r = Test-Python ((Get-Content -LiteralPath $Nota -TotalCount 1).Trim())
            if ($r) { return $r }
        }
        foreach ($nombre in "python", "python3") {
            foreach ($c in @(Get-Command $nombre -CommandType Application -ErrorAction SilentlyContinue)) {
                $r = Test-Python $c.Source
                if ($r) { return $r }
            }
        }
        $py = Get-Command py -CommandType Application -ErrorAction SilentlyContinue | Select-Object -First 1
        if ($py) {
            $r = Test-Python $py.Source "-3"
            if ($r) { return $r }
        }
    }
    if (Test-Path -LiteralPath $local) { return (Test-Python $local) }
    return $null
}

function Install-Python {
    $arq = $env:PROCESSOR_ARCHITEW6432
    if (-not $arq) { $arq = $env:PROCESSOR_ARCHITECTURE }
    $clave = switch ($arq) { "AMD64" { "amd64" } "ARM64" { "arm64" } default { $null } }
    if (-not $clave) {
        throw "Este equipo es de $arq y no hay Python portatil para el. Instala Python 3.9 o superior desde https://www.python.org/downloads/ y vuelve a correr esto."
    }
    $nombre = "python-$PY_VERSION-embed-$clave.zip"
    $url = "https://www.python.org/ftp/python/$PY_VERSION/$nombre"
    $zip = Join-Path ([IO.Path]::GetTempPath()) ("brand-motion-" + $nombre)

    Write-Host "Bajando Python $PY_VERSION oficial (python.org, unos 11 MB)..."
    try { [Net.ServicePointManager]::SecurityProtocol = [Net.ServicePointManager]::SecurityProtocol -bor [Net.SecurityProtocolType]::Tls12 } catch {}
    Invoke-WebRequest -UseBasicParsing -Uri $url -OutFile $zip

    $suma = (Get-FileHash -LiteralPath $zip -Algorithm SHA256).Hash.ToLower()
    if ($suma -ne $SUMAS[$clave]) {
        Remove-Item -LiteralPath $zip -Force
        throw "La suma SHA-256 de la descarga no coincide con la esperada: descarga descartada. Vuelve a intentarlo."
    }

    if (Test-Path -LiteralPath $Dest) { Remove-Item -LiteralPath $Dest -Recurse -Force }
    New-Item -ItemType Directory -Force -Path $Dest | Out-Null
    Expand-Archive -LiteralPath $zip -DestinationPath $Dest -Force
    Remove-Item -LiteralPath $zip -Force

    $exe = Join-Path $Dest "python.exe"
    $firma = Get-AuthenticodeSignature -LiteralPath $exe
    if ($firma.Status -ne "Valid" -or $firma.SignerCertificate.Subject -notmatch "Python Software Foundation") {
        Remove-Item -LiteralPath $Dest -Recurse -Force
        throw "La firma digital de python.exe no es la de la Python Software Foundation: instalacion descartada."
    }
    Write-Host "Python $PY_VERSION instalado en $Dest (firma y suma verificadas)."
}

try {
    New-Item -ItemType Directory -Force -Path $Base | Out-Null
    $python = Find-Python
    if ($python) {
        Write-Host "Python ya esta en este equipo: $python"
    } else {
        Write-Host "No hay Python 3.9 o superior en este equipo: se instala uno portatil en $Dest (no pide administrador ni cambia el sistema)."
        Install-Python
        $python = Test-Python (Join-Path $Dest "python.exe")
        if (-not $python) { throw "Python se descargo pero no arranca en este equipo." }
    }
    [IO.File]::WriteAllText($Nota, $python + "`n", (New-Object System.Text.UTF8Encoding($false)))
    Write-Host "PYTHON=$python"
} catch {
    Write-Host ("ERROR: " + $_.Exception.Message)
    exit 1
}

if ($SoloPython) { exit 0 }

$env:PYTHONIOENCODING = "utf-8"
& $python (Join-Path $Aqui "bm.py") instalar --si
$codigo = $LASTEXITCODE
if ($codigo -eq 0) {
    Write-Host ""
    Write-Host "Equipo preparado. Usa este Python para los comandos de brand-motion:"
    Write-Host "PYTHON=$python"
}
exit $codigo
