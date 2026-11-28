param([Parameter(Mandatory=$true)][string]$Demo)
$ErrorActionPreference='Stop'
$dir=(Resolve-Path -LiteralPath $Demo).Path
$body=(ConvertFrom-Markdown -Path (Join-Path $dir 'Walkthrough.md')).Html
$head=@'
<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Riverside Clinical Pavilion · Plumbing Engine</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#f5f4ef;color:#12272d;font:17px/1.55 "Segoe UI",sans-serif}main{max-width:1040px;margin:auto;padding:40px 44px 90px;background:#fff}h1{font-family:Georgia,serif;font-size:clamp(32px,5vw,64px);line-height:1.05;color:#123c42;margin:0 0 12px}h2{font-size:23px;font-weight:500;color:#397174;margin:0 0 30px}h3{scroll-margin-top:15px;border-top:2px solid #1d6265;padding-top:22px;margin:46px 0 16px;font-size:26px;line-height:1.2}h4{color:#165256;font-size:20px;margin:30px 0 6px}a{color:#075c75}table{width:100%;border-collapse:collapse;font-size:.89em;overflow-wrap:anywhere}th{background:#134a50;color:white;text-align:left}td,th{padding:8px 10px;vertical-align:top;border-bottom:1px solid #cddad8}tbody tr:nth-child(even){background:#eff5f3}nav{background:#edf5f2;border-left:4px solid #3f827e;padding:15px 22px;margin:24px 0}nav a{display:inline-block;margin:4px 12px 4px 0}li{margin:.45em 0}code{overflow-wrap:anywhere}@media print{body,main{background:white;padding:0;font-size:10pt}h3,h4,tr{break-inside:avoid}h3,h4{break-after:avoid}nav{display:none}}@media(max-width:650px){main{padding:24px 15px}table{display:block;overflow:auto}}
</style><main>
'@
$nav='<nav aria-label="Guide sections">'+(([regex]::Matches($body,'<h3 id="([^"]+)">(.+?)</h3>') | ForEach-Object {'<a href="#'+$_.Groups[1].Value+'">'+$_.Groups[2].Value+'</a>'}) -join '')+'</nav>'
$body=$body.Replace('</h2>',"</h2>$nav")
Set-Content -LiteralPath (Join-Path $dir 'Walkthrough.html') -Value ($head+$body+'</main></html>') -Encoding utf8
foreach($name in @('Open-Demo.cmd','Open-Demo.ps1','build_demo.py','drawing.py','options.py','benchmark_retry.py','reference_forms.py','document_run.py','walkthrough.md','publish.ps1')){
    if($name -in @('Open-Demo.cmd','Open-Demo.ps1')){ Copy-Item -LiteralPath (Join-Path $PSScriptRoot $name) -Destination $dir }
    else{ $src=Join-Path $dir 'rebuild'; New-Item -Path $src -ItemType Directory -Force | Out-Null; Copy-Item -LiteralPath (Join-Path $PSScriptRoot $name) -Destination $src }
}
Copy-Item -LiteralPath (Join-Path $PSScriptRoot 'Open-Demo.cmd'),(Join-Path $PSScriptRoot 'Open-Demo.ps1') -Destination $src

