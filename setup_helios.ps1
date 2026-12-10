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
ssh -o StrictHostKeyChecking=yes -p $Port $remote 'mkdir -p "$HOME/public_html/python-lab" && test -w "$HOME/public_html/python-lab" && echo SSH_OK'
CheckExit
$hostLine="[$SshHost]:$Port"
$verified=ssh-keygen -F $hostLine -f $known | Where-Object { $_ -notmatch '^#' }
if (-not $verified) { throw 'No previously trusted host key in known_hosts; verify the fingerprint first.' }
$key=Join-Path $HOME '.ssh\python-lab-deploy'
if (-not (Test-Path $key)) { Write-Host 'Press Enter twice for an empty passphrase (dedicated CI key).'; ssh-keygen -t ed25519 -f $key -C 'python-lab-ci'; CheckExit }
# Append only the new public key; keep all old access keys. Restrict forwarding.
$pub=(Get-Content "$key.pub" -Raw).Trim()
('restrict '+$pub) | ssh -o StrictHostKeyChecking=yes -p $Port $remote 'umask 077; mkdir -p ~/.ssh; chmod 700 ~/.ssh; tr -d "\r" >> ~/.ssh/authorized_keys; chmod 600 ~/.ssh/authorized_keys'
CheckExit
ssh -o BatchMode=yes -o IdentitiesOnly=yes -o StrictHostKeyChecking=yes -i $key -p $Port $remote 'test -w "$HOME/public_html/python-lab" && echo DEPLOY_KEY_OK'
CheckExit
# No key or token outputs to the chat or repository.
Get-Content $key -Raw | gh secret set HELIOS_SSH_KEY -R $Repo; CheckExit
($verified -join "`n") | gh secret set HELIOS_KNOWN_HOSTS -R $Repo; CheckExit
@{HELIOS_HOST=$SshHost;HELIOS_PORT="$Port";HELIOS_USER=$SshUser;HELIOS_DIR='public_html/python-lab';HELIOS_URL="https://se.ifmo.ru/~$SshUser/python-lab/"}.GetEnumerator() | ForEach-Object { gh variable set $_.Key -b $_.Value -R $Repo; CheckExit }
Write-Host 'Helios settings saved. Verify repository Pages Source = GitHub Actions before merging.'
