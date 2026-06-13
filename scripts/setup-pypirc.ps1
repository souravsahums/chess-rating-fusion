# Safely write ~/.pypirc with PyPI + TestPyPI tokens.
# Prompts for each token interactively — tokens never appear in shell history,
# command transcripts, clipboard managers, or chat. Run once, then delete or
# ignore this script.
#
# Usage:
#   .\scripts\setup-pypirc.ps1
#
# Prereqs:
#   You have already REVOKED any token previously pasted anywhere insecure,
#   and generated fresh tokens at:
#     https://pypi.org/manage/account/token/
#     https://test.pypi.org/manage/account/token/

$ErrorActionPreference = 'Stop'

$pypircPath = Join-Path $HOME '.pypirc'

if (Test-Path $pypircPath) {
    $reply = Read-Host "~/.pypirc already exists. Overwrite? (y/N)"
    if ($reply -ne 'y' -and $reply -ne 'Y') {
        Write-Host "Aborted. Existing file kept." -ForegroundColor Yellow
        exit 0
    }
}

function Read-Token([string]$label) {
    $sec = Read-Host "Paste $label token (input hidden, starts with 'pypi-')" -AsSecureString
    $bstr = [System.Runtime.InteropServices.Marshal]::SecureStringToBSTR($sec)
    try {
        $plain = [System.Runtime.InteropServices.Marshal]::PtrToStringBSTR($bstr)
    } finally {
        [System.Runtime.InteropServices.Marshal]::ZeroFreeBSTR($bstr)
    }
    if (-not $plain.StartsWith('pypi-')) {
        throw "That doesn't look like a PyPI token (should start with 'pypi-')."
    }
    return $plain
}

$pypiToken     = Read-Token 'PRODUCTION PyPI'
$testPypiToken = Read-Token 'TestPyPI'

$content = @"
[distutils]
index-servers =
    pypi
    testpypi

[pypi]
username = __token__
password = $pypiToken

[testpypi]
repository = https://test.pypi.org/legacy/
username = __token__
password = $testPypiToken
"@

# Write with no BOM (twine reads it fine either way, but cleaner).
[System.IO.File]::WriteAllText($pypircPath, $content, (New-Object System.Text.UTF8Encoding $false))

# Lock the ACL: remove inherited permissions, grant only the current user
# Read+Write. This means other local accounts (incl. admins via their own
# profile) cannot read the tokens without taking ownership.
icacls $pypircPath /inheritance:r /grant:r "$($env:USERNAME):(R,W)" | Out-Null

Write-Host ""
Write-Host "Wrote $pypircPath and locked ACL to $env:USERNAME only." -ForegroundColor Green
Write-Host "Verify with: icacls $pypircPath" -ForegroundColor Gray

# Clear the in-memory token strings as best PowerShell allows.
$pypiToken = $null
$testPypiToken = $null
[System.GC]::Collect()
