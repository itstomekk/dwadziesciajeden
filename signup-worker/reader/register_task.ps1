$ErrorActionPreference = 'Stop'
# Registers the invitation reply reader: every 10 minutes, hidden, current user, no admin needed.
# Off switch: create C:\Users\Lenovo\.secrets\dj-invitations\reader.off  (or Unregister-ScheduledTask -TaskName DjInviteReplyReader)
$name = 'DjInviteReplyReader'
$py = 'C:\Python314\pythonw.exe'
$script = Join-Path $PSScriptRoot 'run_reader.pyw'
$action = New-ScheduledTaskAction -Execute $py -Argument ('"' + $script + '"')
$trigger = New-ScheduledTaskTrigger -Once -At (Get-Date).AddMinutes(1) `
  -RepetitionInterval (New-TimeSpan -Minutes 10) -RepetitionDuration (New-TimeSpan -Days 3650)
$settings = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries `
  -StartWhenAvailable -MultipleInstances IgnoreNew -ExecutionTimeLimit (New-TimeSpan -Minutes 3) -Hidden
$principal = New-ScheduledTaskPrincipal -UserId $env:USERNAME -LogonType Interactive -RunLevel Limited
Register-ScheduledTask -TaskName $name -Action $action -Trigger $trigger -Settings $settings `
  -Principal $principal -Description 'Forwards replies to the Dwadziesciajeden invitation bot to Tomek as a Nostr DM. Off switch: .secrets\dj-invitations\reader.off' -Force | Out-Null
$i = Get-ScheduledTaskInfo -TaskName $name
'{0} next={1}' -f $name, $i.NextRunTime
