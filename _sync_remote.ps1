# 把 docs/index.html 同步到 GitHub：优先 git push，失败则走 Contents API
$ErrorActionPreference = 'Continue'
$env:GIT_TERMINAL_PROMPT = '0'
$git = 'C:\Program Files\Git\cmd\git.exe'
$d = 'C:\Users\Administrator\Desktop\learning-plan-backend'
Set-Location $d

$done = $false
for ($i = 1; $i -le 8; $i++) {
    $o = (& $git push origin main 2>&1 | Out-String)
    if ($o -match 'main -> main|up-to-date|Everything up-to-date') { "PUSH OK (try $i)"; $done = $true; break }
    "push try $i failed: " + (($o -split "`n" | Where-Object { $_ -match 'fatal|error' }) -join ' ')
    Start-Sleep -Seconds 20
}

if (-not $done) {
    "falling back to Contents API"
    $cred = "protocol=https`nhost=github.com`n`n" | & $git credential fill 2>$null
    $token = ($cred | Where-Object { $_ -like 'password=*' }) -replace '^password=', ''
    if (-not $token) { 'NO_TOKEN'; exit 1 }
    $h = @{ Authorization = "token $token"; 'User-Agent' = 'ps'; Accept = 'application/vnd.github+json' }
    $p = "$d\docs\index.html"
    $b64 = [Convert]::ToBase64String([IO.File]::ReadAllBytes($p))
    $ok = $false
    for ($k = 1; $k -le 8; $k++) {
        try {
            $cur = Invoke-RestMethod -Uri 'https://api.github.com/repos/mixian123987/career-plan-cn/contents/docs/index.html' -Headers $h -TimeoutSec 30
            $body = @{ message = 'feat: restore Weread channel, keep local mark-as-unreadable'; content = $b64; sha = $cur.sha; branch = 'main' } | ConvertTo-Json -Compress
            $r = Invoke-RestMethod -Method Put -Uri 'https://api.github.com/repos/mixian123987/career-plan-cn/contents/docs/index.html' -Headers $h -Body ([Text.Encoding]::UTF8.GetBytes($body)) -ContentType 'application/json' -TimeoutSec 120
            "API OK commit=" + $r.commit.sha.Substring(0, 7) + " size=" + $r.content.size
            $ok = $true
            break
        } catch {
            "api try $k failed: " + $_.Exception.Message
            Start-Sleep -Seconds 20
        }
    }
    if (-not $ok) { 'SYNC_FAILED'; exit 1 }
}
