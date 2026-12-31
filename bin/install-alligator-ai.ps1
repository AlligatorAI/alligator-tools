[CmdletBinding()]
param(
    [Parameter(Mandatory = $true)]
    [ValidateSet('codex', 'claude', 'both')]
    [string]$Client,
    [ValidateSet('auto', 'desktop', 'cli', 'cloud')]
    [string]$Runtime = 'auto',
    [switch]$McpOnly
)
$ErrorActionPreference = 'Stop'
$PSNativeCommandUseErrorActionPreference = $false
# Use the user's Python without changing execution policy or installing software.
foreach ($candidate in @('py.exe', 'python.exe', 'python3.exe')) {
    $command = Get-Command $candidate -CommandType Application -ErrorAction SilentlyContinue
    if (-not $command) { continue }
    $pythonArgs = @()
    if ($candidate -eq 'py.exe') { $pythonArgs += '-3' }
    & $command.Source @pythonArgs -I -c "import sys; sys.exit(0 if sys.version_info >= (3, 9) else 1)" 2>$null
    if ($LASTEXITCODE -ne 0) { continue }
    $options = @()
    if ($McpOnly) { $options += '--mcp-only' }
    & $command.Source @pythonArgs -I (Join-Path $PSScriptRoot 'alligator-ai.py') install --client $Client --runtime $Runtime @options
    exit $LASTEXITCODE
}
Write-Error 'Python 3.9 or newer is required. Install Python for this Windows user, then retry.'
exit 1
