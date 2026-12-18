#!/usr/bin/env python3
"""Python runner and input validator for mob-ota-updates-feature-gating."""

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Dict, List

SKILL_SPEC: Dict[str, Any] = json.loads(r"""{
  "id": "088",
  "slug": "mob-ota-updates-feature-gating",
  "title": "Safe Over-the-Air (OTA) Updates and Force-Upgrade Version Gates",
  "description": "Designs safe Over-the-Air JS/asset update pipelines and minimum-version force-upgrade gates with rollback protection and native binary compatibility checks.",
  "category": "Mobile, Desktop & Extensions",
  "language": "en",
  "nd30Compliant": false,
  "inputsRequired": [
    {
      "field": "OTA Platform",
      "detail": "EAS Update, Shorebird (Flutter), or self-hosted bundle server."
    },
    {
      "field": "Versioning Scheme",
      "detail": "SemVer app version, build number, and runtimeVersion policy."
    },
    {
      "field": "Remote Config Source",
      "detail": "Endpoint or Firebase Remote Config returning min_supported_version and latest_version."
    },
    {
      "field": "Rollout Strategy",
      "detail": "Staged percentage rollout, channel mapping (prod/staging), and emergency kill switch."
    }
  ],
  "workflowSteps": [
    {
      "stepTitle": "Enforce Runtime Version Compatibility",
      "actions": [
        "Configure runtimeVersion policy (e.g., fingerprint or native-build-hash) so JS/Dart patches only target matching binaries.",
        "Separate release channels (preview, staging, production) to prevent test bundles from reaching prod users."
      ]
    },
    {
      "stepTitle": "Implement Startup Fetch and Safe Apply Policy",
      "actions": [
        "Download OTA bundles in the background and apply on next cold restart (or prompt user) instead of mid-session swaps.",
        "Configure fallback timeouts (e.g., <= 3s) so slow networks never block app launch."
      ]
    },
    {
      "stepTitle": "Build Minimum-Version Gate and Kill Switch",
      "actions": [
        "Fetch remote version config on launch/resume comparing current SemVer against min_required_version.",
        "Render a non-dismissible Force Update screen linking to App Store / Play Store when below minimum."
      ]
    },
    {
      "stepTitle": "Add Crash-Loop Detection and Rollback",
      "actions": [
        "Mark an applied OTA update as healthy only after the app survives past initial render and auth hydration.",
        "Automatically revert to the embedded binary bundle if launch crashes twice consecutively."
      ]
    },
    {
      "stepTitle": "Verify Native-Change Guardrails in CI",
      "actions": [
        "Block OTA publish workflows in CI if native ios/ or android/ files or native dependencies changed.",
        "Test forced-upgrade UX and OTA rollback with simulated broken bundles in staging."
      ]
    }
  ],
  "rules": [
    "SemVer comparison must compare major, minor, and patch integers numerically (never lexicographically: '1.10.0' > '1.9.0').",
    "OTA launch check timeout must be <= 3,000 ms to avoid cold-start degradation.",
    "Any change to native dependencies, permissions, or Info.plist/AndroidManifest requires a full store binary release."
  ],
  "pitfalls": [
    "Comparing version strings alphabetically so '1.10.0' is treated as older than '1.2.0'.",
    "Applying an OTA bundle immediately on launch with an infinite timeout, leaving offline users stuck on splash.",
    "Publishing an OTA bundle that references a newly added native module not present in older store binaries."
  ],
  "checklist": [
    "Runtime-versioned OTA channel configuration with CI native-change guard.",
    "SemVer-safe soft/force-upgrade gate backed by remote config.",
    "Crash-loop rollback mechanism and embedded fallback verification.",
    "Documented emergency rollback and staged rollout runbook."
  ]
}""")


def build_template() -> Dict[str, str]:
    """Create starter JSON keyed by every required field."""
    return {item["field"]: "" for item in SKILL_SPEC["inputsRequired"]}


def validate_payload(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Validate input JSON against required fields."""
    missing: List[str] = []
    present: List[str] = []
    for item in SKILL_SPEC["inputsRequired"]:
        field = item["field"]
        val = payload.get(field)
        if val is None or (isinstance(val, str) and not val.strip()):
            missing.append(field)
        else:
            present.append(field)
    total = len(SKILL_SPEC["inputsRequired"])
    score = round((len(present) / total) * 100, 1) if total else 100.0
    return {
        "skill": SKILL_SPEC["slug"],
        "ready": len(missing) == 0,
        "readinessPercent": score,
        "presentFields": present,
        "missingFields": missing,
    }


def render_runbook(payload: Dict[str, Any]) -> str:
    """Render structured Markdown runbook from supplied inputs."""
    lines = [
        f"# Runbook: [{SKILL_SPEC['id']}] {SKILL_SPEC['title']}",
        f"- Category: {SKILL_SPEC['category']}",
        "",
        "## Provided Inputs",
    ]
    for item in SKILL_SPEC["inputsRequired"]:
        field = item["field"]
        lines.append(f"- **{field}**: {payload.get(field, '<missing>')}")
    lines.append("")
    lines.append("## Workflow Steps")
    for idx, step in enumerate(SKILL_SPEC["workflowSteps"], start=1):
        lines.append(f"{idx}. **{step['stepTitle']}**")
        for act in step["actions"]:
            lines.append(f"   - {act}")
    lines.append("")
    lines.append("## Checklist")
    for chk in SKILL_SPEC["checklist"]:
        lines.append(f"- [ ] {chk}")
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description=f"Runner for {SKILL_SPEC['slug']}")
    parser.add_argument("--info", action="store_true")
    parser.add_argument("--checklist", action="store_true")
    parser.add_argument("--template", metavar="FILE")
    parser.add_argument("--validate", metavar="FILE")
    parser.add_argument("--runbook", metavar="FILE")
    args = parser.parse_args()

    if args.template:
        out_path = Path(args.template)
        out_path.write_text(json.dumps(build_template(), indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"Wrote starter input template to {out_path}")
        return 0
    if args.validate:
        data = json.loads(Path(args.validate).read_text(encoding="utf-8"))
        report = validate_payload(data)
        print(json.dumps(report, indent=2, ensure_ascii=False))
        return 0 if report["ready"] else 2
    if args.runbook:
        data = json.loads(Path(args.runbook).read_text(encoding="utf-8"))
        print(render_runbook(data))
        return 0
    if args.checklist:
        for idx, chk in enumerate(SKILL_SPEC["checklist"], start=1):
            print(f"{idx}. [ ] {chk}")
        return 0

    print(json.dumps({
        "id": SKILL_SPEC["id"],
        "slug": SKILL_SPEC["slug"],
        "title": SKILL_SPEC["title"],
        "category": SKILL_SPEC["category"],
        "requiredInputCount": len(SKILL_SPEC["inputsRequired"]),
        "workflowStepCount": len(SKILL_SPEC["workflowSteps"]),
    }, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
