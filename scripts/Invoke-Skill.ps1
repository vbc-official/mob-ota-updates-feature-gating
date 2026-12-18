<#
.SYNOPSIS
PowerShell runner for standalone skill repository mob-ota-updates-feature-gating.
#>
[CmdletBinding()]
param(
    [ValidateSet('Info', 'Checklist', 'Template', 'Validate', 'InstallLocal')]
    [string]$Mode = 'Info',
    [string]$Path = '',
    [string]$TargetDir = '.agents/skills/mob-ota-updates-feature-gating'
)

$ErrorActionPreference = 'Stop'
$SkillId = '088'
$SkillSlug = 'mob-ota-updates-feature-gating'
$RepoUrl = 'https://github.com/vbc-official/mob-ota-updates-feature-gating.git'

$RequiredInputs = @(
    @{ Field = 'OTA Platform'; Detail = 'EAS Update, Shorebird (Flutter), or self-hosted bundle server.' },
    @{ Field = 'Versioning Scheme'; Detail = 'SemVer app version, build number, and runtimeVersion policy.' },
    @{ Field = 'Remote Config Source'; Detail = 'Endpoint or Firebase Remote Config returning min_supported_version and latest_version.' },
    @{ Field = 'Rollout Strategy'; Detail = 'Staged percentage rollout, channel mapping (prod/staging), and emergency kill switch.' }
)
$Checklist = @(
    'Runtime-versioned OTA channel configuration with CI native-change guard.',
    'SemVer-safe soft/force-upgrade gate backed by remote config.',
    'Crash-loop rollback mechanism and embedded fallback verification.',
    'Documented emergency rollback and staged rollout runbook.'
)

switch ($Mode) {
    'Info' {
        [PSCustomObject]@{
            Id = $SkillId
            Slug = $SkillSlug
            Title = 'Safe Over-the-Air (OTA) Updates and Force-Upgrade Version Gates'
            Category = 'Mobile, Desktop & Extensions'
            RequiredInputs = $RequiredInputs.Count
            ChecklistItems = $Checklist.Count
            CloneCommand = "git clone $RepoUrl $TargetDir"
        } | Format-List
    }
    'Checklist' {
        for ($i = 0; $i -lt $Checklist.Count; $i++) {
            Write-Output ("{0}. [ ] {1}" -f ($i + 1), $Checklist[$i])
        }
    }
    'Template' {
        $outPath = if ($Path) { $Path } else { "$SkillSlug-input.json" }
        $tpl = [ordered]@{}
        foreach ($item in $RequiredInputs) { $tpl[$item.Field] = '' }
        $tpl | ConvertTo-Json -Depth 4 | Set-Content -Path $outPath -Encoding UTF8
        Write-Output "Created template at $outPath"
    }
    'Validate' {
        if (-not $Path -or -not (Test-Path $Path)) { throw "Provide an existing JSON file via -Path." }
        $payload = Get-Content -Path $Path -Raw -Encoding UTF8 | ConvertFrom-Json
        $missing = @()
        $present = @()
        foreach ($item in $RequiredInputs) {
            $f = $item.Field
            $val = $payload.$f
            if ($null -eq $val -or [string]::IsNullOrWhiteSpace([string]$val)) { $missing += $f } else { $present += $f }
        }
        [PSCustomObject]@{ Skill = $SkillSlug; Ready = ($missing.Count -eq 0); Present = $present; Missing = $missing } | ConvertTo-Json -Depth 4
        if ($missing.Count -gt 0) { exit 2 }
    }
    'InstallLocal' {
        git clone $RepoUrl $TargetDir
    }
}
