# Script PowerShell pour modifier le PATH systeme pour utiliser CUDA 12.9 uniquement
# Doit etre execute en tant qu'administrateur
# Ce script modifie le PATH, INCLUDE et LIB au niveau systeme

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Modification du PATH systeme pour CUDA 12.9" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Chercher CUDA 12.9 dans plusieurs emplacements possibles
$possiblePaths = @(
    "C:\Program Files\NVIDIA GPU Computing Toolkit\CUDA\v12.9",
    "C:\Program Files (x86)\NVIDIA GPU Computing Toolkit\CUDA\v12.9",
    "C:\CUDA\v12.9"
)

$CUDA_129_PATH = $null
foreach ($path in $possiblePaths) {
    if (Test-Path $path) {
        # Verifier si le dossier existe (nvcc.exe peut ne pas etre present mais les headers/lib oui)
        $includePath = Join-Path $path "include"
        if (Test-Path $includePath) {
            $CUDA_129_PATH = $path
            Write-Host "CUDA 12.9 trouve a: $CUDA_129_PATH" -ForegroundColor Green
            $nvccPath = Join-Path $path "bin\nvcc.exe"
            if (-not (Test-Path $nvccPath)) {
                Write-Host "ATTENTION: nvcc.exe non trouve, mais le dossier CUDA 12.9 existe." -ForegroundColor Yellow
                Write-Host "Le script continuera quand meme avec ce chemin." -ForegroundColor Yellow
            }
            break
        }
    }
}

# Si pas trouve, utiliser le chemin par defaut
if (-not $CUDA_129_PATH) {
    $defaultPath = "C:\Program Files\NVIDIA GPU Computing Toolkit\CUDA\v12.9"
    Write-Host "CUDA 12.9 non trouve automatiquement." -ForegroundColor Yellow
    Write-Host "Emplacements verifies:" -ForegroundColor Yellow
    foreach ($path in $possiblePaths) {
        $exists = if (Test-Path $path) { "EXISTE" } else { "N'EXISTE PAS" }
        Write-Host "  - $path ($exists)" -ForegroundColor Gray
    }
    Write-Host ""
    Write-Host "Utilisation du chemin par defaut: $defaultPath" -ForegroundColor Cyan
    Write-Host "Si ce chemin est incorrect, modifiez le script pour utiliser le bon chemin." -ForegroundColor Yellow
    $CUDA_129_PATH = $defaultPath
}

$CUDA_129_BIN = Join-Path $CUDA_129_PATH "bin"
$CUDA_129_INCLUDE = Join-Path $CUDA_129_PATH "include"
$CUDA_129_LIB = Join-Path $CUDA_129_PATH "lib\x64"

Write-Host ""

Write-Host "CUDA 12.9 detecte a: $CUDA_129_PATH" -ForegroundColor Green
Write-Host ""

# Verifier les privileges administrateur
$isAdmin = ([Security.Principal.WindowsPrincipal] [Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)
if (-not $isAdmin) {
    Write-Host "ATTENTION: Ce script necessite des privileges administrateur!" -ForegroundColor Yellow
    Write-Host "Relancez PowerShell en tant qu'administrateur et reexecutez ce script." -ForegroundColor Yellow
    Write-Host ""
    Write-Host "Pour executer en tant qu'administrateur:" -ForegroundColor Yellow
    Write-Host "1. Clic droit sur PowerShell" -ForegroundColor Yellow
    Write-Host "2. Selectionnez 'Executer en tant qu'administrateur'" -ForegroundColor Yellow
    Write-Host "3. Naviguez vers ce dossier et executez: .\fix_cuda_path_system.ps1" -ForegroundColor Yellow
    Read-Host "Appuyez sur Entree pour quitter"
    exit 1
}

Write-Host "Privileges administrateur confirmes." -ForegroundColor Green
Write-Host ""

# Obtenir le PATH systeme actuel
Write-Host "Lecture du PATH systeme actuel..." -ForegroundColor Cyan
$systemPath = [Environment]::GetEnvironmentVariable("PATH", "Machine")
if (-not $systemPath) {
    $systemPath = ""
    Write-Host "PATH systeme vide, creation d'un nouveau PATH." -ForegroundColor Yellow
} else {
    $pathCount = ($systemPath -split ';').Count
    Write-Host "PATH systeme actuel contient $pathCount chemins." -ForegroundColor Gray
}

# Supprimer tous les chemins CUDA du PATH
Write-Host "Suppression de tous les chemins CUDA du PATH..." -ForegroundColor Cyan
$pathParts = $systemPath -split ';'
$cudaPathsRemoved = 0
$filteredPath = @($CUDA_129_BIN)
foreach ($part in $pathParts) {
    if ($part -and ($part -notmatch 'CUDA')) {
        $filteredPath += $part
    } elseif ($part -and ($part -match 'CUDA')) {
        $cudaPathsRemoved++
    }
}
$newPath = $filteredPath -join ';'

Write-Host "  - $cudaPathsRemoved chemin(s) CUDA supprime(s)" -ForegroundColor Gray
Write-Host "  - CUDA 12.9 ajoute en priorite" -ForegroundColor Gray
Write-Host ""

# Modifier le PATH systeme
Write-Host "Modification du PATH systeme..." -ForegroundColor Cyan
try {
    [Environment]::SetEnvironmentVariable("PATH", $newPath, "Machine")
    Write-Host "OK PATH systeme modifie avec succes!" -ForegroundColor Green
    Write-Host "  CUDA 12.9 est maintenant en priorite dans le PATH." -ForegroundColor Green
} catch {
    Write-Host "ERREUR lors de la modification du PATH: $_" -ForegroundColor Red
    Read-Host "Appuyez sur Entree pour quitter"
    exit 1
}

Write-Host ""

# Modifier aussi INCLUDE
Write-Host "Modification de INCLUDE systeme..." -ForegroundColor Cyan
$systemInclude = [Environment]::GetEnvironmentVariable("INCLUDE", "Machine")
if ($systemInclude) {
    $includeParts = $systemInclude -split ';'
    $cudaIncludeRemoved = 0
    $filteredInclude = @($CUDA_129_INCLUDE)
    foreach ($part in $includeParts) {
        if ($part -and ($part -notmatch 'CUDA')) {
            $filteredInclude += $part
        } elseif ($part -and ($part -match 'CUDA')) {
            $cudaIncludeRemoved++
        }
    }
    $newInclude = $filteredInclude -join ';'
    Write-Host "  - $cudaIncludeRemoved chemin(s) CUDA supprime(s) de INCLUDE" -ForegroundColor Gray
} else {
    $newInclude = $CUDA_129_INCLUDE
    Write-Host "  - INCLUDE systeme vide, creation d'un nouveau INCLUDE" -ForegroundColor Gray
}

try {
    [Environment]::SetEnvironmentVariable("INCLUDE", $newInclude, "Machine")
    Write-Host "OK INCLUDE systeme modifie avec succes!" -ForegroundColor Green
} catch {
    Write-Host "ATTENTION: Impossible de modifier INCLUDE: $_" -ForegroundColor Yellow
}

Write-Host ""

# Modifier aussi LIB
Write-Host "Modification de LIB systeme..." -ForegroundColor Cyan
$systemLib = [Environment]::GetEnvironmentVariable("LIB", "Machine")
if ($systemLib) {
    $libParts = $systemLib -split ';'
    $cudaLibRemoved = 0
    $filteredLib = @($CUDA_129_LIB)
    foreach ($part in $libParts) {
        if ($part -and ($part -notmatch 'CUDA')) {
            $filteredLib += $part
        } elseif ($part -and ($part -match 'CUDA')) {
            $cudaLibRemoved++
        }
    }
    $newLib = $filteredLib -join ';'
    Write-Host "  - $cudaLibRemoved chemin(s) CUDA supprime(s) de LIB" -ForegroundColor Gray
} else {
    $newLib = $CUDA_129_LIB
    Write-Host "  - LIB systeme vide, creation d'un nouveau LIB" -ForegroundColor Gray
}

try {
    [Environment]::SetEnvironmentVariable("LIB", $newLib, "Machine")
    Write-Host "OK LIB systeme modifie avec succes!" -ForegroundColor Green
} catch {
    Write-Host "ATTENTION: Impossible de modifier LIB: $_" -ForegroundColor Yellow
}

Write-Host ""
Write-Host "========================================" -ForegroundColor Green
Write-Host "Modifications terminees avec succes!" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Green
Write-Host ""
Write-Host "RESUME DES MODIFICATIONS:" -ForegroundColor Cyan
Write-Host "  - PATH systeme: Tous les chemins CUDA supprimes, CUDA 12.9 ajoute en priorite" -ForegroundColor White
Write-Host "  - INCLUDE systeme: Tous les chemins CUDA supprimes, CUDA 12.9 ajoute en priorite" -ForegroundColor White
Write-Host "  - LIB systeme: Tous les chemins CUDA supprimes, CUDA 12.9 ajoute en priorite" -ForegroundColor White
Write-Host ""
Write-Host "ATTENTION IMPORTANTE:" -ForegroundColor Yellow
Write-Host "  Vous devez REDEMARRER votre ordinateur" -ForegroundColor Yellow
Write-Host "  pour que les modifications prennent effet dans tous les processus." -ForegroundColor Yellow
Write-Host ""
Write-Host "Apres le redemarrage, relancez la compilation de custom_rasterizer." -ForegroundColor Cyan
Write-Host ""
Read-Host "Appuyez sur Entree pour quitter"
