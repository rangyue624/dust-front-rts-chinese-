param(
    [string]$Action = "menu",
    [switch]$NoPause
)

$ErrorActionPreference = "Stop"
if ($PSVersionTable.PSVersion.Major -ge 7) {
    $PSNativeCommandUseErrorActionPreference = $false
}
$script:RepoRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$script:VenvDir = Join-Path $script:RepoRoot ".venv"
$script:VenvPython = Join-Path $script:VenvDir "Scripts\python.exe"
$script:RunPy = Join-Path $script:RepoRoot "run.py"
$script:RequirementsFile = Join-Path $script:RepoRoot "requirements.txt"


function Write-Info {
    # Print an informational message.
    param([string]$Message)
    Write-Host "[INFO] $Message" -ForegroundColor Cyan
}


function Write-Success {
    # Print a success message.
    param([string]$Message)
    Write-Host "[OK] $Message" -ForegroundColor Green
}


function Write-WarningMessage {
    # Print a warning message.
    param([string]$Message)
    Write-Host "[WARN] $Message" -ForegroundColor Yellow
}


function Write-ErrorMessage {
    # Print an error message.
    param([string]$Message)
    Write-Host "[ERROR] $Message" -ForegroundColor Red
}


function Pause-IfNeeded {
    # Keep the window open for double-click usage.
    if (-not $NoPause) {
        Write-Host ""
        Read-Host "Press Enter to exit" | Out-Null
    }
}


function Get-SystemPythonCommand {
    # Resolve a usable system Python command for bootstrapping the local venv.
    $pyCommand = Get-Command py -ErrorAction SilentlyContinue
    if ($pyCommand) {
        & $pyCommand.Source -3 --version *> $null
        if ($LASTEXITCODE -eq 0) {
            return @{
                Command = $pyCommand.Source
                Arguments = @("-3")
            }
        }
    }

    $pythonCommand = Get-Command python -ErrorAction SilentlyContinue
    if ($pythonCommand) {
        & $pythonCommand.Source --version *> $null
        if ($LASTEXITCODE -eq 0) {
            return @{
                Command = $pythonCommand.Source
                Arguments = @()
            }
        }
    }

    return $null
}


function Ensure-LocalVenv {
    # Create the local virtual environment when it does not exist yet.
    if (Test-Path $script:VenvPython) {
        return $true
    }

    $pythonInfo = Get-SystemPythonCommand
    if (-not $pythonInfo) {
        Write-ErrorMessage "Python was not found."
        Write-Host "Please install Python 3.12+ and enable the 'Add Python to PATH' option."
        Write-Host "Download: https://www.python.org/downloads/windows/"
        return $false
    }

    Write-Info "Creating local runtime environment for the tool..."
    & $pythonInfo.Command @($pythonInfo.Arguments + @("-m", "venv", $script:VenvDir))
    if ($LASTEXITCODE -ne 0 -or -not (Test-Path $script:VenvPython)) {
        Write-ErrorMessage "Failed to create the local runtime environment."
        return $false
    }

    Write-Success "Local runtime environment created."
    return $true
}


function Ensure-Pip {
    # Ensure pip is available inside the local virtual environment.
    & $script:VenvPython -m pip --version *> $null
    if ($LASTEXITCODE -eq 0) {
        return $true
    }

    Write-Info "Bootstrapping pip..."
    & $script:VenvPython -m ensurepip --upgrade
    if ($LASTEXITCODE -ne 0) {
        Write-ErrorMessage "Failed to initialize pip."
        return $false
    }

    return $true
}


function Ensure-Dependencies {
    # Install the tool dependencies if they are not ready yet.
    if (-not (Ensure-LocalVenv)) {
        return $false
    }

    if (-not (Ensure-Pip)) {
        return $false
    }

    & $script:VenvPython -c "import importlib.util, sys; sys.exit(0 if importlib.util.find_spec('UnityPy') else 1)" *> $null
    if ($LASTEXITCODE -eq 0) {
        return $true
    }

    Write-Info "Installing required packages..."
    & $script:VenvPython -m pip install --upgrade pip
    if ($LASTEXITCODE -ne 0) {
        Write-WarningMessage "Pip upgrade failed, continuing with the current version."
    }

    & $script:VenvPython -m pip install -r $script:RequirementsFile
    if ($LASTEXITCODE -ne 0) {
        Write-ErrorMessage "Failed to install dependencies. Check your network connection and try again."
        return $false
    }

    Write-Success "Dependencies are ready."
    return $true
}


function Invoke-RunPy {
    # Run the main Python entry point with the selected command.
    param([string]$CommandName)
    & $script:VenvPython $script:RunPy $CommandName | Out-Host
    return $LASTEXITCODE
}


function Invoke-ToolAction {
    # Execute one of the supported user-facing actions.
    param([string]$SelectedAction)

    switch ($SelectedAction.ToLowerInvariant()) {
        "install" {
            return [int](-not (Ensure-Dependencies))
        }
        "status" {
            if (-not (Ensure-Dependencies)) {
                return 1
            }
            return (Invoke-RunPy "status")
        }
        "patch" {
            if (-not (Ensure-Dependencies)) {
                return 1
            }
            return (Invoke-RunPy "translate")
        }
        "translate" {
            if (-not (Ensure-Dependencies)) {
                return 1
            }
            return (Invoke-RunPy "translate")
        }
        "restore" {
            if (-not (Ensure-Dependencies)) {
                return 1
            }
            return (Invoke-RunPy "restore")
        }
        default {
            Write-ErrorMessage "Unknown action: $SelectedAction"
            return 1
        }
    }
}


function Show-Menu {
    # Display an interactive menu for users who prefer a single entry point.
    Write-Host ""
    Write-Host "Dust Front RTS Demo Chinese Tool"
    Write-Host "1. One-click translate"
    Write-Host "2. Restore original files"
    Write-Host "3. Check current status"
    Write-Host "4. Install or repair runtime"
    Write-Host "5. Exit"
    Write-Host ""

    $choice = Read-Host "Please enter a number"
    switch ($choice) {
        "1" { return "translate" }
        "2" { return "restore" }
        "3" { return "status" }
        "4" { return "install" }
        "5" { return "exit" }
        default {
            Write-WarningMessage "Invalid option."
            return "menu"
        }
    }
}


try {
    $selectedAction = $Action

    while ($selectedAction.ToLowerInvariant() -eq "menu") {
        $selectedAction = Show-Menu
    }

    if ($selectedAction.ToLowerInvariant() -eq "exit") {
        exit 0
    }

    $exitCode = Invoke-ToolAction $selectedAction
    if ($exitCode -eq 0) {
        Write-Success "Operation completed."
    }

    exit $exitCode
}
catch {
    Write-ErrorMessage $_.Exception.Message
    exit 1
}
finally {
    Pause-IfNeeded
}
