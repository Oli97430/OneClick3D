# Script PowerShell pour modifier le PATH système pour utiliser CUDA 12.9 uniquement
# Doit être exécuté en tant qu'administrateur

$CUDA_129_PATH = "C:\Program Files\NVIDIA GPU Computing Toolkit\CUDA\v12.9"
$CUDA_129_BIN = Join-Path $CUDA_129_PATH "bin"
$CUDA_129_INCLUDE = Join-Path $CUDA_129_PATH "include"
$CUDA_129_LIB = Join-Path $CUDA_129_PATH "lib\x64"

Write-Host "Modification du PATH système pour utiliser CUDA 12.9 uniquement..." -ForegroundColor Cyan
Write-Host ""

# Vérifier si CUDA 12.9 existe
if (-not (Test-Path (Join-Path $CUDA_129_BIN "nvcc.exe"))) {
    Write-Host "ERREUR: CUDA 12.9 non trouvé à $CUDA_129_PATH" -ForegroundColor Red
    Write-Host "Vérifiez que CUDA 12.9 est installé." -ForegroundColor Red
    Read-Host "Appuyez sur Entrée pour quitter"
    exit 1
}

# Vérifier les privilèges administrateur
$isAdmin = ([Security.Principal.WindowsPrincipal] [Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)
if (-not $isAdmin) {
    Write-Host "ATTENTION: Ce script nécessite des privilèges administrateur!" -ForegroundColor Yellow
    Write-Host "Relancez PowerShell en tant qu'administrateur et réexécutez ce script." -ForegroundColor Yellow
    Read-Host "Appuyez sur Entrée pour quitter"
    exit 1
}

# Obtenir le PATH système actuel
$systemPath = [Environment]::GetEnvironmentVariable("PATH", "Machine")
if (-not $systemPath) {
    $systemPath = ""
}

# Supprimer tous les chemins CUDA du PATH
$pathParts = $systemPath -split ';'
$filteredPath = @($CUDA_129_BIN)
foreach ($part in $pathParts) {
    if ($part -and $part -notmatch 'CUDA') {
        $filteredPath += $part
    }
}
$newPath = $filteredPath -join ';'

# Modifier le PATH système
try {
    [Environment]::SetEnvironmentVariable("PATH", $newPath, "Machine")
    Write-Host "PATH système modifié avec succès!" -ForegroundColor Green
    Write-Host "CUDA 12.9 est maintenant en priorité dans le PATH." -ForegroundColor Green
} catch {
    Write-Host "ERREUR lors de la modification du PATH: $_" -ForegroundColor Red
    Read-Host "Appuyez sur Entrée pour quitter"
    exit 1
}

# Modifier aussi INCLUDE
$systemInclude = [Environment]::GetEnvironmentVariable("INCLUDE", "Machine")
if ($systemInclude) {
    $includeParts = $systemInclude -split ';'
    $filteredInclude = @($CUDA_129_INCLUDE)
    foreach ($part in $includeParts) {
        if ($part -and $part -notmatch 'CUDA') {
            $filteredInclude += $part
        }
    }
    $newInclude = $filteredInclude -join ';'
} else {
    $newInclude = $CUDA_129_INCLUDE
}

try {
    [Environment]::SetEnvironmentVariable("INCLUDE", $newInclude, "Machine")
    Write-Host "INCLUDE système modifié avec succès!" -ForegroundColor Green
} catch {
    Write-Host "ATTENTION: Impossible de modifier INCLUDE: $_" -ForegroundColor Yellow
}

# Modifier aussi LIB
$systemLib = [Environment]::GetEnvironmentVariable("LIB", "Machine")
if ($systemLib) {
    $libParts = $systemLib -split ';'
    $filteredLib = @($CUDA_129_LIB)
    foreach ($part in $libParts) {
        if ($part -and $part -notmatch 'CUDA') {
            $filteredLib += $part
        }
    }
    $newLib = $filteredLib -join ';'
} else {
    $newLib = $CUDA_129_LIB
}

try {
    [Environment]::SetEnvironmentVariable("LIB", $newLib, "Machine")
    Write-Host "LIB système modifié avec succès!" -ForegroundColor Green
} catch {
    Write-Host "ATTENTION: Impossible de modifier LIB: $_" -ForegroundColor Yellow
}

Write-Host ""
Write-Host "Modifications terminées!" -ForegroundColor Green
Write-Host ""
Write-Host "ATTENTION: Vous devez redémarrer votre ordinateur" -ForegroundColor Yellow
Write-Host "pour que les modifications prennent effet dans tous les processus." -ForegroundColor Yellow
Write-Host ""
Read-Host "Appuyez sur Entrée pour quitter"

