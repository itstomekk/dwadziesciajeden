$ErrorActionPreference = 'Stop'
# Registers the invitation reply reader: every 2 weeks (Monday 10:00, runs at next start if the PC was off), hidden, current user, no admin needed.
# Off switch: create C:\Users\Lenovo\.secrets\dj-invitations\reader.off  (or Unregister-ScheduledTask -TaskName Dwadziescia-Jeden-Odpowiedzi-bota)
$name = 'Dwadziescia-Jeden-Odpowiedzi-bota'
$py = 'C:\Python314\pythonw.exe'
$script = Join-Path $PSScriptRoot 'run_reader.pyw'
$action = New-ScheduledTaskAction -Execute $py -Argument ('"' + $script + '"')
$trigger = New-ScheduledTaskTrigger -Weekly -WeeksInterval 2 -DaysOfWeek Monday -At 10:00
$settings = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries `
  -StartWhenAvailable -MultipleInstances IgnoreNew -ExecutionTimeLimit (New-TimeSpan -Minutes 3) -Hidden
$principal = New-ScheduledTaskPrincipal -UserId $env:USERNAME -LogonType Interactive -RunLevel Limited
Register-ScheduledTask -TaskName $name -Action $action -Trigger $trigger -Settings $settings `
  -Principal $principal -Description 'Forwards replies to the Dwadziesciajeden invitation bot to Tomek as a Nostr DM. Off switch: .secrets\dj-invitations\reader.off' -Force | Out-Null
$i = Get-ScheduledTaskInfo -TaskName $name
'{0} next={1}' -f $name, $i.NextRunTime
