# --- Auto-activate .venv for selected folders ---
$targetFolders = @('poc', 'enterprise-rag-pgvector-rbac', 'quality-gate')
# Remove previous handler if profile is reloaded
if ($global:__VenvLocationHandler) {
    $ExecutionContext.SessionState.InvokeCommand.LocationChangedAction =
        [Delegate]::Remove($ExecutionContext.SessionState.InvokeCommand.LocationChangedAction,
                            $global:__VenvLocationHandler)
}
$global:__VenvLocationHandler = [EventHandler[System.Management.Automation.LocationChangedEventArgs]] {
    $leaf    = Split-Path -Leaf $PWD.Path
    $wanted  = $targetFolders -contains $leaf
    $activate = Join-Path $PWD.Path '.venv\Scripts\Activate.ps1'
    $hasVenv = Test-Path -LiteralPath $activate
    if ($wanted -and $hasVenv) {
        $venvRoot = (Resolve-Path (Join-Path $PWD.Path '.venv')).Path
        if ($env:VIRTUAL_ENV -ne $venvRoot) {
            if (Get-Command deactivate -ErrorAction Ignore) { deactivate }
            Write-Host "Activating $venvRoot"
            & $activate
        }
    }
    elseif ($env:VIRTUAL_ENV) {
        if (Get-Command deactivate -ErrorAction Ignore) {
            Write-Host "Deactivating $env:VIRTUAL_ENV"
            deactivate
        }
    }
}
$ExecutionContext.SessionState.InvokeCommand.LocationChangedAction = [Delegate]::Combine(
    $ExecutionContext.SessionState.InvokeCommand.LocationChangedAction,
    $global:__VenvLocationHandler
)

