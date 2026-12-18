#!/usr/bin/env bash
set -euo pipefail

SKILL_ID="088"
SKILL_SLUG="mob-ota-updates-feature-gating"
REPO_URL="https://github.com/vbc-official/mob-ota-updates-feature-gating.git"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

show_help() {
  cat <<EOF
Usage: bash scripts/quickstart.sh [--info | --inputs | --checklist | --template FILE | --validate FILE | --install DIR]
Skill: [${SKILL_ID}] ${SKILL_SLUG}
EOF
}

show_info() {
  printf 'Skill ID: %s\n' "${SKILL_ID}"
  printf 'Slug:     %s\n' "${SKILL_SLUG}"
  printf 'Repo:     %s\n' "${REPO_URL}"
}

show_inputs() {
  printf 'Required inputs for %s:\n' "${SKILL_SLUG}"
  printf '  - %s: %s\n' "OTA Platform" "EAS Update, Shorebird (Flutter), or self-hosted bundle server."
  printf '  - %s: %s\n' "Versioning Scheme" "SemVer app version, build number, and runtimeVersion policy."
  printf '  - %s: %s\n' "Remote Config Source" "Endpoint or Firebase Remote Config returning min_supported_version and latest_version."
  printf '  - %s: %s\n' "Rollout Strategy" "Staged percentage rollout, channel mapping (prod/staging), and emergency kill switch."
}

show_checklist() {
  printf 'Verification checklist for %s:\n' "${SKILL_SLUG}"
  printf '%s\n' "1. [ ] Runtime-versioned OTA channel configuration with CI native-change guard."
  printf '%s\n' "2. [ ] SemVer-safe soft/force-upgrade gate backed by remote config."
  printf '%s\n' "3. [ ] Crash-loop rollback mechanism and embedded fallback verification."
  printf '%s\n' "4. [ ] Documented emergency rollback and staged rollout runbook."
}

MODE="${1:---info}"
case "${MODE}" in
  --help|-h) show_help ;;
  --info) show_info ;;
  --inputs) show_inputs ;;
  --checklist) show_checklist ;;
  --template)
    OUT_FILE="${2:-input-template.json}"
    if command -v python >/dev/null 2>&1; then python "${SCRIPT_DIR}/run_skill.py" --template "${OUT_FILE}"; else node "${SCRIPT_DIR}/validate_skill.js" --template "${OUT_FILE}"; fi
    ;;
  --validate)
    IN_FILE="${2:?Missing input JSON file path}"
    if command -v python >/dev/null 2>&1; then python "${SCRIPT_DIR}/run_skill.py" --validate "${IN_FILE}"; else node "${SCRIPT_DIR}/validate_skill.js" --validate "${IN_FILE}"; fi
    ;;
  --install)
    TARGET_DIR="${2:-.agents/skills/${SKILL_SLUG}}"
    git clone "${REPO_URL}" "${TARGET_DIR}"
    ;;
  *)
    show_help
    exit 1
    ;;
esac
