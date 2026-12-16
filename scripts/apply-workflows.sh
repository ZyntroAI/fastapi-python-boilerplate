#!/usr/bin/env bash
#
# apply-workflows.sh
#
# Validates CI workflow drafts and installs them into .github/workflows/.
# Writes only to .github/workflows/. Never touches app/, services/, or migrations.
#
# Runs on macOS /bin/bash (3.2) and Linux.
#   Required:    git
#   Recommended: actionlint   (brew install actionlint)
#   Optional:    gh           (GitHub CLI, for --check-config)
#
set -euo pipefail

DEST_REL=".github/workflows"
SRC_DIR="./workflow-drafts"
CONFIG_FILE=""
DRY_RUN=0
BRANCH=""
PUSH=0
CHECK_CONFIG=0
SKIP_LINT=0
ASSUME_YES=0
WARNINGS=0
TMP_DIR=""

log()        { printf '%s\n' "$*"; }
warn()       { printf 'WARN:  %s\n' "$*" >&2; WARNINGS=$((WARNINGS + 1)); }
die()        { printf 'ERROR: %s\n' "$*" >&2; exit 1; }
need_value() { [ -n "${2:-}" ] || die "$1 requires a value"; }
cleanup()    { if [ -n "$TMP_DIR" ]; then rm -rf "$TMP_DIR"; fi; }
trap cleanup EXIT

usage() {
  cat <<EOF
Usage: $(basename "$0") [options]

  -s, --src DIR       Folder with workflow drafts (default: ./workflow-drafts)
  -c, --config FILE   Required vars/secrets list (default: <src>/required-config.txt)
  -n, --dry-run       Validate and show the diff; write nothing
  -b, --branch NAME   Create branch NAME and commit the applied workflows
      --push          Push the branch after committing (requires --branch)
      --check-config  Check required vars/secrets exist in GitHub (needs gh)
      --skip-lint     Skip actionlint (not recommended)
  -y, --yes           Don't prompt before writing
  -h, --help          Show this help
EOF
}

# --- arguments ---------------------------------------------------------------
while [ $# -gt 0 ]; do
  case "$1" in
    -s|--src)       need_value "$1" "${2:-}"; SRC_DIR="$2"; shift 2 ;;
    -c|--config)    need_value "$1" "${2:-}"; CONFIG_FILE="$2"; shift 2 ;;
    -b|--branch)    need_value "$1" "${2:-}"; BRANCH="$2"; shift 2 ;;
    -n|--dry-run)   DRY_RUN=1; shift ;;
    --push)         PUSH=1; shift ;;
    --check-config) CHECK_CONFIG=1; shift ;;
    --skip-lint)    SKIP_LINT=1; shift ;;
    -y|--yes)       ASSUME_YES=1; shift ;;
    -h|--help)      usage; exit 0 ;;
    *) die "unknown option: $1 (see --help)" ;;
  esac
done

[ "$PUSH" -eq 0 ] || [ -n "$BRANCH" ] || die "--push requires --branch"
[ -d "$SRC_DIR" ] || die "draft folder not found: $SRC_DIR"
SRC_DIR="$(cd "$SRC_DIR" && pwd)"
CONFIG_FILE="${CONFIG_FILE:-$SRC_DIR/required-config.txt}"

git rev-parse --is-inside-work-tree >/dev/null 2>&1 || die "run this inside a git repository"
REPO_ROOT="$(git rev-parse --show-toplevel)"
DEST_DIR="$REPO_ROOT/$DEST_REL"

# --- collect drafts ----------------------------------------------------------
TMP_DIR="$(mktemp -d "${TMPDIR:-/tmp}/apply-workflows.XXXXXX")"
DRAFTS="$TMP_DIR/drafts.txt"
find "$SRC_DIR" -maxdepth 1 -type f \( -name '*.yml' -o -name '*.yaml' \) | sort > "$DRAFTS"
COUNT="$(wc -l < "$DRAFTS" | tr -d ' ')"
[ "$COUNT" -gt 0 ] || die "no .yml/.yaml drafts in $SRC_DIR"
log "Found $COUNT draft(s) in $SRC_DIR"

# --- 1. policy checks --------------------------------------------------------
while IFS= read -r src; do
  name="$(basename "$src")"
  if ! grep -q '^permissions:' "$src"; then
    warn "$name: no top-level permissions block (token gets default scope)"
  fi
  if grep -q 'pull_request_target' "$src"; then
    warn "$name: uses pull_request_target; confirm it never runs untrusted PR code"
  fi
  if grep -Eq 'uses: *[^ ]+@v[0-9]' "$src"; then
    warn "$name: actions pinned to mutable tags; pin to commit SHAs before production"
  fi
done < "$DRAFTS"

# --- 2. lint a staged copy (actionlint resolves local reusable workflows) ----
STAGE="$TMP_DIR/stage"
mkdir -p "$STAGE/$DEST_REL"
while IFS= read -r src; do cp "$src" "$STAGE/$DEST_REL/"; done < "$DRAFTS"

if [ "$SKIP_LINT" -eq 0 ]; then
  command -v actionlint >/dev/null 2>&1 || die "actionlint not found (brew install actionlint), or pass --skip-lint"
  (cd "$STAGE" && actionlint) || die "actionlint reported errors; nothing was written"
  log "actionlint: all drafts passed"
else
  warn "actionlint skipped"
fi

# --- 3. optional: required vars/secrets present in GitHub -------------------
if [ "$CHECK_CONFIG" -eq 1 ]; then
  command -v gh >/dev/null 2>&1 || die "--check-config needs the GitHub CLI (gh)"
  [ -f "$CONFIG_FILE" ] || die "required-config file not found: $CONFIG_FILE"
  log "Checking required config..."
  while read -r kind envname name _rest; do
    case "$kind" in ''|'#'*) continue ;; esac
    case "$kind" in
      secret)   listed="$(gh secret list --env "$envname" 2>/dev/null | awk '{print $1}' || true)" ;;
      variable) listed="$(gh variable list --env "$envname" 2>/dev/null | awk '{print $1}' || true)" ;;
      *) die "unknown kind '$kind' in $CONFIG_FILE (use: secret | variable)" ;;
    esac
    if grep -qx "$name" <<< "$listed"; then
      log "  ok       $envname/$name ($kind)"
    else
      warn "missing  $envname/$name ($kind)"
    fi
  done < "$CONFIG_FILE"
fi

# --- 4. show what would change ----------------------------------------------
NEW=0; CHANGED=0; SAME=0
while IFS= read -r src; do
  name="$(basename "$src")"
  dest="$DEST_DIR/$name"
  if [ ! -f "$dest" ]; then
    log "NEW        $name"; NEW=$((NEW + 1))
  elif cmp -s "$src" "$dest"; then
    log "UNCHANGED  $name"; SAME=$((SAME + 1))
  else
    log "MODIFIED   $name"; CHANGED=$((CHANGED + 1))
    diff -u "$dest" "$src" || true
  fi
done < "$DRAFTS"
log "Summary: $NEW new, $CHANGED modified, $SAME unchanged, $WARNINGS warning(s)"

if [ "$DRY_RUN" -eq 1 ]; then
  log "Dry run: nothing written."
  exit 0
fi

# --- 5. guardrails and confirmation -----------------------------------------
if [ -n "$(git -C "$REPO_ROOT" status --porcelain -- "$DEST_REL")" ]; then
  die "$DEST_REL has uncommitted changes; commit or stash them first"
fi

if [ "$ASSUME_YES" -eq 0 ]; then
  printf 'Write %s file(s) to %s? [y/N] ' "$COUNT" "$DEST_REL"
  read -r reply || reply=""
  case "$reply" in y|Y|yes|YES) ;; *) die "aborted; nothing written" ;; esac
fi

# --- 6. branch, write, commit -----------------------------------------------
if [ -n "$BRANCH" ]; then
  if git -C "$REPO_ROOT" show-ref --verify --quiet "refs/heads/$BRANCH"; then
    die "branch already exists: $BRANCH"
  fi
  git -C "$REPO_ROOT" checkout -b "$BRANCH" >/dev/null
  log "Created branch $BRANCH"
fi

mkdir -p "$DEST_DIR"
while IFS= read -r src; do cp "$src" "$DEST_DIR/"; done < "$DRAFTS"
log "Wrote $COUNT file(s) to $DEST_REL/"

if [ -n "$BRANCH" ]; then
  git -C "$REPO_ROOT" add -- "$DEST_REL"
  if git -C "$REPO_ROOT" diff --cached --quiet; then
    log "No changes to commit."
  else
    git -C "$REPO_ROOT" commit -q -m "ci: apply workflow set ($COUNT files)" \
      -m "All drafts passed actionlint before being written."
    log "Committed to $BRANCH"
  fi
  if [ "$PUSH" -eq 1 ]; then
    git -C "$REPO_ROOT" push -u origin "$BRANCH"
    log "Pushed $BRANCH"
  fi
fi

log ""
log "Next steps:"
log "  1. Re-check config:  $(basename "$0") --src $SRC_DIR --check-config --dry-run"
log "  2. Set missing vars/secrets before the first production deploy."
log "  3. Open a PR and make the Tests and Docker Build checks required on main."
