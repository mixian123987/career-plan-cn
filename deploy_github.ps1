# 把项目推送到 GitHub 并开启 Pages（不打印任何凭据）
$ErrorActionPreference = 'Stop'
$env:GIT_TERMINAL_PROMPT = '0'
$d = 'C:\Users\Administrator\Desktop\learning-plan-backend'
Set-Location $d

$cred = "protocol=https`nhost=github.com`n`n" | git credential fill 2>$null
$token = ($cred | Where-Object { $_ -like 'password=*' }) -replace '^password=', ''
if (-not $token) { 'NO_TOKEN'; exit 1 }
'TOKEN=ok(len ' + $token.Length + ')'

$h = @{ Authorization = "token $token"; 'User-Agent' = 'ps'; Accept = 'application/vnd.github+json' }

$exists = $true
try {
    Invoke-RestMethod -Uri 'https://api.github.com/repos/mixian123987/career-plan-cn' -Headers $h -TimeoutSec 20 | Out-Null
} catch {
    if ($_.Exception.Response.StatusCode.value__ -eq 404) { $exists = $false } else { 'REPO_CHECK_ERROR=' + $_.Exception.Message }
}
'EXISTS=' + $exists

if (-not $exists) {
    $body = @{
        name        = 'career-plan-cn'
        description = '输入职业/学科/专业，生成学习路线与四年课表（纯静态单页）'
        private     = $false
        has_issues  = $false
        has_wiki    = $false
    } | ConvertTo-Json
    $r = Invoke-RestMethod -Method Post -Uri 'https://api.github.com/user/repos' -Headers $h -Body $body -ContentType 'application/json' -TimeoutSec 30
    'CREATED=' + $r.full_name + ' | public=' + (-not $r.private)
}

if (-not (Test-Path "$d\.git")) { git init -q -b main }
git add -A
git -c user.name='mixian123987' -c user.email='mixian_366653@qq.com' commit -q -m "init: 职业/学科学习路线 + 32 个专业四年课表" 2>&1 | Out-Null
git branch -M main
git remote remove origin 2>$null | Out-Null
git remote add origin https://github.com/mixian123987/career-plan-cn.git

$push = git push -u origin main 2>&1 | Out-String
if ($push -match 'error|fatal|denied|Authentication') {
    'PUSH_RETRY_WITH_TOKEN'
    git push -u "https://x-access-token:$token@github.com/mixian123987/career-plan-cn.git" main 2>&1 | Out-Null
    git remote set-url origin https://github.com/mixian123987/career-plan-cn.git
}
'PUSH_DONE=' + ((git log -1 --oneline) -join '')

# 开启 GitHub Pages（源 = main 分支 /docs）
$pagesBody = @{ source = @{ branch = 'main'; path = '/docs' } } | ConvertTo-Json
try {
    $p = Invoke-RestMethod -Method Post -Uri 'https://api.github.com/repos/mixian123987/career-plan-cn/pages' -Headers $h -Body $pagesBody -ContentType 'application/json' -TimeoutSec 30
} catch {
    $err = $_.ErrorDetails.Message
    if ($err -match 'already enabled|409') {
        $p = Invoke-RestMethod -Method Put -Uri 'https://api.github.com/repos/mixian123987/career-plan-cn/pages' -Headers $h -Body $pagesBody -ContentType 'application/json' -TimeoutSec 30
    } else { 'PAGES_ERROR=' + $err }
}
if ($p) { 'PAGES=' + $p.html_url + ' | status=' + $p.status }
