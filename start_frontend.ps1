$envFile = Join-Path $PSScriptRoot ".env"

if (Test-Path -LiteralPath $envFile) {
    Get-Content -LiteralPath $envFile | ForEach-Object {
        $line = $_.Trim()
        if (-not $line -or $line.StartsWith("#") -or -not $line.Contains("=")) {
            return
        }

        $name, $value = $line.Split("=", 2)
        [Environment]::SetEnvironmentVariable($name.Trim(), $value.Trim(), "Process")
    }
}

if (-not $env:PYTHON_EXE) {
    Write-Error "PYTHON_EXE is missing from .env"
    exit 1
}

& $env:PYTHON_EXE (Join-Path $PSScriptRoot "run_frontend.py")

