param(
    [int]$Users = 15,
    [int]$RequestsPerUser = 25,
    [int]$Iterations = 500000,
    [int]$TimeoutSec = 2
)

$url = "http://localhost:8888/api/stress?iterations=$Iterations"
Write-Host "Bat dau XA LU: $Users nguoi cung san ve (tong $($Users * $RequestsPerUser) request cuc nang, timeout ${TimeoutSec}s)..." -ForegroundColor Cyan
Write-Host "1. Nhin cua so 'docker stats' -> thay 3 backend cham tran 25% CPU!" -ForegroundColor Yellow
Write-Host "2. Thu bam F5 o http://localhost:8888 ngay luc nay -> thay web xoay vong lag ro ret!" -ForegroundColor Yellow

$sw = [System.Diagnostics.Stopwatch]::StartNew()
$jobs = @()

for ($u = 1; $u -le $Users; $u++) {
    $jobs += Start-Job -ScriptBlock {
        param($targetUrl, $count, $timeout)
        $results = @()
        for ($i = 1; $i -le $count; $i++) {
            try {
                $res = Invoke-RestMethod -Uri $targetUrl -TimeoutSec $timeout
                $results += $res.server
            } catch {
                $results += "TIMEOUT_QUA_TAI"
            }
        }
        return $results
    } -ArgumentList $url, $RequestsPerUser, $TimeoutSec
}

$allResults = $jobs | Wait-Job | Receive-Job
$jobs | Remove-Job
$sw.Stop()

Write-Host "`n=== KET QUA STRESS TEST ($([math]::Round($sw.Elapsed.TotalSeconds, 2)) giay) ===" -ForegroundColor Green
$allResults | Group-Object | Sort-Object Name | ForEach-Object {
    $color = if ($_.Name -eq "TIMEOUT_QUA_TAI") { "Red" } else { "White" }
    Write-Host ("  {0,-18} : {1} requests" -f $_.Name, $_.Count) -ForegroundColor $color
}
