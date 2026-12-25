#!/usr/bin/env bash
# Copyright 2026 Murat Ahmet Genc. Apache-2.0 WITH LLVM-exception.
# One-time, idempotent publishing setup. Dry-run performs no external or filesystem side effects.
set -euo pipefail
umask 077
REPO="muratagenc/excession"
TAP="muratagenc/homebrew-excession"
BUCKET="muratagenc/scoop-excession"
KEY_UID="excession APT Signing Key (Murat A. Genc) <11024858+muratagenc@users.noreply.github.com>"
CONFIG_DIR="${XDG_CONFIG_HOME:-$HOME/.config}/excession"
MODE="setup"
DRY=0
for arg in "$@"; do
    case "$arg" in
        --dry-run) DRY=1 ;;
        --status) MODE="status" ;;
        -h|--help) printf 'Usage: %s [--dry-run|--status]\n' "$0"; exit 0 ;;
        *) printf 'Unknown option: %s\n' "$arg" >&2; exit 2 ;;
    esac
done
if [ "$DRY" -eq 1 ]; then
    cat <<'EOF'
DRY RUN: no files, keys, repositories, tags, browser windows, secrets or network calls.
Would check gh authentication and GPG; create the non-expiring Ed25519 APT key if absent;
export only packaging/apt/excession-archive-public.asc; send the private key over stdin to
GitHub Actions; create an AES-256 encrypted backup outside this repository; create the
Homebrew tap and Scoop bucket; enable Pages; then configure each channel independently.
PyPI uses OIDC (pending publisher + PYPI_PUBLISH variable). Snap uses SNAPCRAFT_STORE_CREDENTIALS. AUR/Launchpad use SSH+GPG. Flathub/winget/Debian require human review.
EOF
    exit 0
fi

command -v gh >/dev/null 2>&1 || {
    printf 'Install GitHub CLI first (Debian/Ubuntu: sudo apt install gh), then run: gh auth login\n' >&2
    exit 1
}
if [ "$MODE" = "status" ]; then
    python3 -m excession.packaging status
    if ! gh auth status >/dev/null 2>&1; then
        printf 'gh: not authenticated; run gh auth login\n'
        exit 0
    fi
    SECRETS="$(gh secret list --repo "$REPO" --json name --jq '.[].name' 2>/dev/null || true)"
    for name in EXCESSION_APT_GPG_PRIVATE_KEY EXCESSION_PUBLISH_PAT EXCESSION_LAUNCHPAD_SSH_KEY EXCESSION_AUR_SSH_KEY COPR_TOKEN SNAPCRAFT_STORE_CREDENTIALS CHOCOLATEY_API_KEY WINGET_GITHUB_TOKEN; do
        if printf '%s\n' "$SECRETS" | grep -Fxq "$name"; then
            printf '%s: configured\n' "$name"
        else
            printf '%s: missing; dependent channels will be skipped, others continue\n' "$name"
        fi
    done
    PYPI_VAR="$(gh variable get PYPI_PUBLISH --repo "$REPO" 2>/dev/null || true)"
    printf 'PYPI_PUBLISH variable: %s (publish.yml uploads to PyPI only when it is true)\n' "${PYPI_VAR:-unset}"
    printf 'Human-review queues are not inferable from secrets; see packaging/README.md.\n'
    exit 0
fi

gh auth status >/dev/null 2>&1 || { printf 'Run: gh auth login\n' >&2; exit 1; }
command -v gpg >/dev/null 2>&1 || { printf 'Install GnuPG (Debian/Ubuntu: sudo apt install gnupg).\n' >&2; exit 1; }
command -v git >/dev/null 2>&1 || { printf 'Install git first.\n' >&2; exit 1; }
ROOT="$(git rev-parse --show-toplevel)"
cd "$ROOT"

ensure_repo() {
    if ! gh repo view "$1" >/dev/null 2>&1; then
        gh repo create "$1" --public --description "$2"
    else
        printf 'Repository already exists: %s\n' "$1"
    fi
}
ensure_repo "$TAP" "excession Homebrew tap"
ensure_repo "$BUCKET" "excession Scoop bucket"

if ! gh api "repos/$REPO/pages" >/dev/null 2>&1; then
    gh api --method POST "repos/$REPO/pages" -f 'source[branch]=gh-pages' -f 'source[path]=/' >/dev/null
fi

FPR="$(gpg --list-secret-keys --with-colons "$KEY_UID" 2>/dev/null | awk -F: '$1 == "fpr" {print $10; exit}' || true)"
if [ -z "$FPR" ]; then
    # Non-expiring signing-only key: an expiring archive key would break every apt client together.
    gpg --batch --pinentry-mode loopback --passphrase '' --quick-generate-key "$KEY_UID" ed25519 sign never
    FPR="$(gpg --list-secret-keys --with-colons "$KEY_UID" | awk -F: '$1 == "fpr" {print $10; exit}')"
fi
[ -n "$FPR" ] || { printf 'Could not determine signing-key fingerprint.\n' >&2; exit 1; }
gpg --armor --export "$FPR" > packaging/apt/excession-archive-public.asc
printf 'Public APT key exported (fingerprint %s).\n' "$FPR"
# Stdin, never an argv value or repository file. gh reads the secret body from stdin.
gpg --armor --export-secret-keys "$FPR" | gh secret set EXCESSION_APT_GPG_PRIVATE_KEY --repo "$REPO"
printf '%s' "$FPR" | gh secret set EXCESSION_APT_GPG_KEY_ID --repo "$REPO"
mkdir -p "$CONFIG_DIR"
chmod 700 "$CONFIG_DIR"
if [ ! -f "$CONFIG_DIR/signing-key.asc.gpg" ]; then
    printf 'GPG will now ask for a new passphrase for the encrypted backup (input is hidden by pinentry).\n'
    gpg --armor --export-secret-keys "$FPR" | gpg --yes --symmetric --cipher-algo AES256 --output "$CONFIG_DIR/signing-key.asc.gpg"
fi
chmod 600 "$CONFIG_DIR/signing-key.asc.gpg"

open_page() {
    printf '\n%s\n' "$1"
    if command -v xdg-open >/dev/null 2>&1; then xdg-open "$1" >/dev/null 2>&1 || true
    elif command -v open >/dev/null 2>&1; then open "$1" >/dev/null 2>&1 || true
    else printf 'Open this URL manually: %s\n' "$1"
    fi
}
save_token() {
    local name="$1" url="$2" value tmp
    open_page "$url"
    printf 'Paste the token for %s (hidden; empty Enter skips this channel only): ' "$name"
    read -r -s value
    printf '\n'
    [ -n "$value" ] || return 0
    printf '%s' "$value" | gh secret set "$name" --repo "$REPO"
    mkdir -p "$CONFIG_DIR"
    touch "$CONFIG_DIR/keys.txt"
    chmod 600 "$CONFIG_DIR/keys.txt"
    tmp="$(mktemp "$CONFIG_DIR/keys.txt.XXXXXX")"
    grep -v "^${name}=" "$CONFIG_DIR/keys.txt" > "$tmp" || true
    printf '%s=%s\n' "$name" "$value" >> "$tmp"
    chmod 600 "$tmp"
    mv "$tmp" "$CONFIG_DIR/keys.txt"
    value=''
}
# Only token APIs are prompted for tokens. SSH and review channels are intentionally different adapters.
save_token COPR_TOKEN 'https://copr.fedorainfracloud.org/api/'
save_token SNAPCRAFT_STORE_CREDENTIALS 'https://snapcraft.io/account'
save_token CHOCOLATEY_API_KEY 'https://community.chocolatey.org/account'
save_token WINGET_GITHUB_TOKEN 'https://github.com/settings/tokens'
# D-052 PyPI: trusted publishing (OIDC). The environments must exist; the variable is set only after the human step.
for env_name in pypi testpypi; do
    gh api --method PUT "repos/$REPO/environments/$env_name" >/dev/null
done
open_page 'https://pypi.org/manage/account/publishing/'
printf 'ONE-TIME (Murat): PyPI -> Publishing -> Add a pending publisher: project excession, owner muratagenc, repo excession,\n'
printf '  workflow publish.yml, environment pypi. (Optional dry run: same on test.pypi.org with environment testpypi.) No token.\n'
printf 'Type yes once the pending publisher is saved (anything else leaves PyPI publishing skipped): '
read -r pypi_done
if [ "$pypi_done" = "yes" ]; then gh variable set PYPI_PUBLISH --repo "$REPO" --body true; fi
printf 'ONE-TIME (Murat): snapcraft login; snapcraft register excession; snapcraft export-login creds.txt;\n'
printf '  gh secret set SNAPCRAFT_STORE_CREDENTIALS --repo %s < creds.txt; rm creds.txt\n' "$REPO"
printf '  Then request auto-connect of hardware-observe + system-observe at https://forum.snapcraft.io (category store-requests).\n'
open_page 'https://launchpad.net/~muratagenc'
printf 'Create ppa:muratagenc/excession and enroll Launchpad SSH + source-signing GPG keys; dput uses SSH, not a token.\n'
open_page 'https://aur.archlinux.org/account/'
printf 'Enroll an AUR SSH public key. Import its private key as EXCESSION_AUR_SSH_KEY with: gh secret set EXCESSION_AUR_SSH_KEY --repo %s < PRIVATE_KEY_FILE\n' "$REPO"
open_page 'https://github.com/flathub/flathub/fork'
printf 'Flathub submission is a reviewed PR; CI may build but must not call it accepted.\n'
printf '\nSetup complete. Re-run safely at any time. Inspect independent channel readiness with:\n  %s --status\n' "$0"
