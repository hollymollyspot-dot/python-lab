#!/usr/bin/env bash
set -euo pipefail
# Values configured in GitHub variables/secrets, never copied from another account.
: "${HELIOS_HOST:?}" "${HELIOS_PORT:?}" "${HELIOS_USER:?}" "${HELIOS_DIR:?}" "${HELIOS_URL:?}" "${DEPLOY_KEY:?}" "${KNOWN_HOSTS:?}"
[[ "$HELIOS_USER" =~ ^[a-zA-Z0-9_-]+$ && "$HELIOS_HOST" =~ ^[a-zA-Z0-9.-]+$ && "$HELIOS_PORT" =~ ^[0-9]+$ ]]
# Require a dedicated path below public_html, no root or traversal.
[[ "$HELIOS_DIR" =~ ^public_html/[a-zA-Z0-9_-]+/?$ ]]
umask 077
key_dir=$(mktemp -d); trap 'rm -rf "$key_dir"' EXIT
printf '%s\n' "$DEPLOY_KEY" > "$key_dir/key"
printf '%s\n' "$KNOWN_HOSTS" > "$key_dir/known_hosts"
ssh_opts=(-i "$key_dir/key" -o IdentitiesOnly=yes -o BatchMode=yes -o StrictHostKeyChecking=yes -o "UserKnownHostsFile=$key_dir/known_hosts" -o ConnectTimeout=20 -p "$HELIOS_PORT")
remote="$HELIOS_USER@$HELIOS_HOST"
ssh "${ssh_opts[@]}" "$remote" "mkdir -p '$HELIOS_DIR' && test -w '$HELIOS_DIR'"
# Do not delete unrelated pre-existing remote files. New deploy path is dedicated.
rsync -avz --delay-updates -e "ssh -i $key_dir/key -o IdentitiesOnly=yes -o BatchMode=yes -o StrictHostKeyChecking=yes -o UserKnownHostsFile=$key_dir/known_hosts -p $HELIOS_PORT" "$1/" "$remote:$HELIOS_DIR/"

# The private key remains only in the temporary directory until the live HTTP check finishes.
python3 scripts/healthcheck.py "$HELIOS_URL" "$GITHUB_SHA" "$EXPECTED_DATA" --ssh-host "$remote" --ssh-port "$HELIOS_PORT" --ssh-key "$key_dir/key" --known-hosts "$key_dir/known_hosts"
