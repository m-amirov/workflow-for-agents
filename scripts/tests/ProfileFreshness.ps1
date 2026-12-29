# Explicit network check. No local project checkout, credentials or profile is changed.
$ErrorActionPreference = 'Stop'
$root = [IO.Path]::GetFullPath((Join-Path $PSScriptRoot '..\..'))
. (Join-Path $root 'scripts\SkillUtils.ps1')
$blocked = 0
foreach ($id in @('dachametr','eskizno','ludory','twork')) {
    $profile = (Get-ProjectProfile $root $id).Document
    $url = [string]$profile.canonical_repository
    if ($url -notmatch '^https://github\.com/m-amirov/[a-zA-Z0-9._-]+$') {
        throw "Unexpected profile remote for $id"
    }
    $actual = $null
    $result = & git ls-remote --exit-code $url refs/heads/main
    if ($LASTEXITCODE -eq 0 -and $result -match '^([a-f0-9]{40})\s+refs/heads/main$') {
        $actual = $Matches[1]
    }
    $status = if (-not $actual) { 'REMOTE_UNVERIFIED' }
        elseif ($actual -ne $profile.source_sha) { 'PROFILE_STALE' }
        else { 'REMOTE_MATCH' }
    if ($status -ne 'REMOTE_MATCH') { $blocked++ }
    Write-Output "$id $status profile=$($profile.source_sha) remote=$actual"
}
if ($blocked) { throw "$blocked profile(s) require remote verification or review" }
