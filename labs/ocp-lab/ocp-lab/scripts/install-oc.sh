#!/usr/bin/env bash
# Installs oc into ~/.local/bin inside WSL (no sudo needed)
set -euo pipefail
case "$(uname -m)" in
  x86_64)  file=openshift-client-linux.tar.gz ;;
  aarch64) file=openshift-client-linux-arm64.tar.gz ;;
  *) echo "Unsupported CPU: $(uname -m)"; exit 1 ;;
esac
tmp=$(mktemp -d)
curl -fL "https://mirror.openshift.com/pub/openshift-v4/clients/ocp/stable/$file" -o "$tmp/oc.tar.gz"
mkdir -p "$HOME/.local/bin"
tar -xzf "$tmp/oc.tar.gz" -C "$HOME/.local/bin" oc kubectl
rm -rf "$tmp"
grep -q '.local/bin' "$HOME/.bashrc" || echo 'export PATH="$HOME/.local/bin:$PATH"' >> "$HOME/.bashrc"
"$HOME/.local/bin/oc" version --client
echo "Now run: source ~/.bashrc"
