# Run on Windows after GitHub CLI authentication, in your own PowerShell.
# Secrets stay on your machine and go directly to GitHub encrypted secrets.
param([Parameter(Mandatory=$true)][string]$SshUser,
      [Parameter(Mandatory=$true)][string]$SshHost,[int]$Port=2222,
      [string]$Repo='hollymollyspot-dot/python-lab')
$ErrorActionPreference='Stop'
function CheckExit { if ($LASTEXITCODE -ne 0) { throw "Command failed: $LASTEXITCODE" } }
$remote="$SshUser@$SshHost"
$known=Join-Path $HOME '.ssh\known_hosts'
# Never trust an unverified ssh-keyscan response. If this fails, obtain/confirm the official fingerprint independently, then establish a normal SSH connection.
$hostLine="[$SshHost]:$Port"
$verified=ssh-keygen -F $hostLine -f $known | Where-Object { $_ -notmatch '^#' }
if (-not $verified) { throw 'No previously trusted host key in known_hosts; verify the fingerprint first.' }
$key=Join-Path $HOME '.ssh\python-lab-deploy'
if (-not (Test-Path $key)) { Write-Host 'Press Enter twice for an empty passphrase (dedicated CI key).'; ssh-keygen -t ed25519 -f $key -C 'python-lab-ci'; CheckExit }
# Check existing key first; if it works, do not append another copy.
$testCommand='test -w "$HOME/public_html/python-lab" && echo DEPLOY_KEY_OK'
ssh -o BatchMode=yes -o IdentitiesOnly=yes -o StrictHostKeyChecking=yes -i $key -p $Port $remote $testCommand
if ($LASTEXITCODE -ne 0) {
    # Never pipe into ssh during interactive password login on Windows.
    # Only the PUBLIC key is sent as a quoted, validated command argument.
    $pub=(Get-Content "$key.pub" -Raw).Trim() -split '\s+'
    if ($pub.Count -lt 2 -or $pub[0] -ne 'ssh-ed25519' -or $pub[1] -notmatch '^[A-Za-z0-9+/=]+$') { throw 'Unexpected public-key format' }
    $line="restrict $($pub[0]) $($pub[1]) python-lab-ci"
    $install="umask 077; mkdir -p ~/.ssh; chmod 700 ~/.ssh; touch ~/.ssh/authorized_keys; grep -Fqx '$line' ~/.ssh/authorized_keys || echo '$line' >> ~/.ssh/authorized_keys; chmod 600 ~/.ssh/authorized_keys"
    Write-Host 'Enter your Helios password when the SSH terminal asks for it.'
    ssh -o StrictHostKeyChecking=yes -p $Port $remote $install
    CheckExit
    ssh -o BatchMode=yes -o IdentitiesOnly=yes -o StrictHostKeyChecking=yes -i $key -p $Port $remote $testCommand
    CheckExit
}
# No key or token outputs to the chat or repository.
# Use cmd file redirection, not a PowerShell-to-native stdin pipeline.
# The private key itself is never put in command-line arguments.
Write-Host 'Saving HELIOS_SSH_KEY in GitHub...'
cmd.exe /d /c ('gh secret set HELIOS_SSH_KEY -R "{0}" < "{1}"' -f $Repo,$key)
CheckExit
Write-Host 'HELIOS_SSH_KEY saved.'
$hostFile=[System.IO.Path]::GetTempFileName()
try {
    $verified | Set-Content -LiteralPath $hostFile -Encoding ascii
    Write-Host 'Saving HELIOS_KNOWN_HOSTS in GitHub...'
    cmd.exe /d /c ('gh secret set HELIOS_KNOWN_HOSTS -R "{0}" < "{1}"' -f $Repo,$hostFile)
    CheckExit
    Write-Host 'HELIOS_KNOWN_HOSTS saved.'
} finally { Remove-Item -LiteralPath $hostFile -Force }
Write-Host 'Saving deployment variables in GitHub...'
@{HELIOS_HOST=$SshHost;HELIOS_PORT="$Port";HELIOS_USER=$SshUser;HELIOS_DIR='public_html/python-lab';HELIOS_URL="https://se.ifmo.ru/~$SshUser/python-lab/"}.GetEnumerator() | ForEach-Object { gh variable set $_.Key -b $_.Value -R $Repo; CheckExit; Write-Host ($_.Key + ' saved.') }
Write-Host 'Helios settings saved. Ready for the full CI deployment.'
