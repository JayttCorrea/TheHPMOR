# One Blender at a time: low priority, 3 CPU threads, tied to 3 of the 12 logical processors. Reports peak CPU, GPU and memory.
param([string]$Blend, [string]$Script, [string[]]$Rest, [int]$Limit = 100)
for ($i = 0; $i -lt 10 -and (Get-Process blender -ErrorAction SilentlyContinue); $i++) { Start-Sleep 1 }   # one that is just closing
if (Get-Process blender -ErrorAction SilentlyContinue) { 'Another Blender is open; not starting.'; exit 1 }
$q = @('--background', '-t', '3', $Blend, '--python-exit-code', '1', '--python', $Script, '--') + $Rest | ForEach-Object { '"' + $_ + '"' }
$log = [IO.Path]::GetTempFileName()
$p = Start-Process 'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe' -ArgumentList ($q -join ' ') -PassThru -NoNewWindow -RedirectStandardOutput $log -RedirectStandardError "$log.err"
$null = $p.Handle; $p.PriorityClass = 'BelowNormal'; $p.ProcessorAffinity = [IntPtr]0x700
$cpu = 0; $ram = 0; $gpu = 0; $t = Get-Date; $last = 0
while (-not $p.HasExited) {
  Start-Sleep -Milliseconds 1000; $p.Refresh(); if ($p.HasExited) { break }
  $now = $p.TotalProcessorTime.TotalSeconds; $cpu = [math]::Max($cpu, ($now - $last) / 12 * 100); $last = $now; $ram = [math]::Max($ram, $p.WorkingSet64 / 1MB)
  $g = nvidia-smi --query-gpu=utilization.gpu --format=csv,noheader,nounits; $gpu = [math]::Max($gpu, [int]("$g".Trim()))
  if (((Get-Date) - $t).TotalSeconds -gt $Limit) { $p.Kill(); 'Stopped at the time limit.'; break }
}
Get-Content $log, "$log.err" | Select-String -CaseSensitive '^RENDER|^CHECK|Error|line \d' | ForEach-Object { $_.Line }
'Took {0:n0} s; Blender peak: {1:n0}% of all CPU, {2:n0} MB; GPU peak {3}%' -f ((Get-Date) - $t).TotalSeconds, $cpu, $ram, $gpu
