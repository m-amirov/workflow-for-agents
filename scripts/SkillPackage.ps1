# Package first-party WFA references in memory. Planning and preflight must
# hash the same bytes as staging without writing files or requiring Python.
function Get-SkillPackageHashes {
    param([object]$Skill)
    $hashes = Get-FileHashes $Skill.Directory
    $resources = $Skill.Resources
    if ($null -eq $resources -or $Skill.SourceRelative -like 'skills/gamedev/*') { return $hashes }

    $queue = New-Object System.Collections.Queue
    foreach ($key in @($hashes.Keys)) {
        if ($key -like '*.md' -and $key -notlike 'references/gamedev-*/UPSTREAM.md' -and
            $key -notlike 'references/gamedev-*/references/*') {
            $queue.Enqueue($key)
        }
    }
    $sharedRoot = 'references/wfa/'
    $seen = @{}
    while ($queue.Count) {
        $key = $queue.Dequeue()
        if ($seen.ContainsKey($key)) { continue }
        $seen[$key] = $true
        $shared = $key.StartsWith($sharedRoot)
        if ($shared) {
            $source = $key.Substring($sharedRoot.Length)
            if ($hashes.ContainsKey($key) -or $source -notin $resources.shared) {
                throw "Undeclared or conflicting package resource: $key"
            }
            $file = $Skill.RepoRoot
            foreach ($part in $source.Split('/')) {
                if ($part -notmatch '^[a-z0-9][a-z0-9._-]*$') { throw "Invalid resource path: $source" }
                $file = Join-Path $file $part
                Assert-NotLinked $file
            }
        } else {
            $file = Join-Path $Skill.Directory $key
        }
        $bytes = [IO.File]::ReadAllBytes($file)
        if ($key -like '*.md') {
            $original = [Text.Encoding]::UTF8.GetString($bytes)
            $prefix = ('../' * ($key.Split('/').Length - 1)) + $sharedRoot
            # Only plain relative WFA links. Never follow arbitrary paths or
            # copy sibling Skills into a selective install.
            $text = [regex]::Replace($original, '(?<!!)\[([^\]\r\n]+)\]\(([a-zA-Z0-9._/-]+)\)', {
                param($link)
                $href = $link.Groups[2].Value
                if (-not $shared -and -not $href.StartsWith('../')) { return $link.Value }
                $absolute = [IO.Path]::GetFullPath((Join-Path (Split-Path -Parent $file) $href))
                $relative = Get-RelativeFilePath $absolute $Skill.RepoRoot
                if (-not $shared -and $relative.StartsWith($Skill.SourceRelative + '/')) { return $link.Value }
                $label = $link.Groups[1].Value
                if ($relative -in $resources.shared) {
                    $queue.Enqueue($sharedRoot + $relative)
                    return "[$label]($prefix$relative)"
                }
                if ($relative -in $resources.historical) {
                    return "[$label](https://github.com/m-amirov/workflow-for-agents/blob/$($resources.evidenceRevision)/$relative)"
                }
                if ($relative -match '^skills/(?:gamedev/)?[^/]+/([^/]+)/(.+)$') {
                    $peer = $Matches[1]
                    $resource = $Matches[2]
                    if ($resource -eq 'SKILL.md') {
                        if ($label -eq $peer) { return $peer }
                        return ('{0} (Skill {1})' -f $label,$peer)
                    }
                    return ('{0} (Skill {1}, {2})' -f $label,$peer,$resource)
                }
                throw "Unresolved WFA package link in $key -> $href"
            })
            if (-not $shared -and $text -ceq $original) { continue }
            $bytes = [Text.Encoding]::UTF8.GetBytes($text)
        }
        $Skill.PackageFiles[$key] = $bytes
        $sha = [Security.Cryptography.SHA256]::Create()
        try { $hashes[$key] = [BitConverter]::ToString($sha.ComputeHash($bytes)).Replace('-', '').ToLowerInvariant() }
        finally { $sha.Dispose() }
    }
    return $hashes
}

function Write-SkillPackageFile {
    param([object]$Skill,[string]$Key,[string]$Target)
    $parent = Split-Path -Parent $Target
    if (-not (Test-Path -LiteralPath $parent)) {
        New-Item -ItemType Directory -Path $parent -Force | Out-Null
    }
    if ($Skill.PackageFiles.ContainsKey($Key)) {
        [IO.File]::WriteAllBytes($Target, $Skill.PackageFiles[$Key])
    } else {
        Copy-Item -LiteralPath (Join-Path $Skill.Directory $Key) -Destination $Target -Force
    }
}
