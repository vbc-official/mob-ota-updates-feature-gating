#!/usr/bin/env node
"use strict";

const fs = require("fs");
const path = require("path");

const SKILL_SPEC = {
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
};

function buildTemplate() {
  const tpl = {};
  for (const item of SKILL_SPEC.inputsRequired) {
    tpl[item.field] = "";
  }
  return tpl;
}

function validateInput(payload) {
  const present = [];
  const missing = [];
  for (const item of SKILL_SPEC.inputsRequired) {
    const val = payload[item.field];
    if (val === undefined || val === null || String(val).trim() === "") missing.push(item.field);
    else present.push(item.field);
  }
  const total = SKILL_SPEC.inputsRequired.length;
  const score = total > 0 ? Math.round((present.length / total) * 1000) / 10 : 100;
  return { slug: SKILL_SPEC.slug, ready: missing.length === 0, readinessPercent: score, presentFields: present, missingFields: missing };
}

function renderFullPlaybook(payload) {
  const val = validateInput(payload || {});
  const out = [
    `# Playbook: [${SKILL_SPEC.id}] ${SKILL_SPEC.title}`,
    `Ready: ${val.ready} (${val.readinessPercent}%)`,
    "",
    "## Steps",
  ];
  SKILL_SPEC.workflowSteps.forEach((s, i) => {
    out.push(`${i + 1}. ${s.stepTitle}`);
    s.actions.forEach((a) => out.push(`   - ${a}`));
  });
  out.push("", "## Rules");
  SKILL_SPEC.rules.forEach((r) => out.push(`- ${r}`));
  return out.join("\n");
}

function main() {
  const args = process.argv.slice(2);
  const tplIdx = args.indexOf("--template");
  if (tplIdx !== -1 && args[tplIdx + 1]) {
    const target = path.resolve(args[tplIdx + 1]);
    fs.writeFileSync(target, JSON.stringify(buildTemplate(), null, 2) + "\n", "utf8");
    console.log("Created template:", target);
    return;
  }
  const valIdx = args.indexOf("--validate");
  if (valIdx !== -1 && args[valIdx + 1]) {
    const result = validateInput(JSON.parse(fs.readFileSync(path.resolve(args[valIdx + 1]), "utf8")));
    console.log(JSON.stringify(result, null, 2));
    if (!result.ready) process.exitCode = 2;
    return;
  }
  if (args.includes("--checklist")) {
    SKILL_SPEC.checklist.forEach((item, i) => console.log(`${i + 1}. [ ] ${item}`));
    return;
  }
  console.log(JSON.stringify({
    id: SKILL_SPEC.id,
    slug: SKILL_SPEC.slug,
    title: SKILL_SPEC.title,
    category: SKILL_SPEC.category,
    requiredFields: SKILL_SPEC.inputsRequired.map((x) => x.field),
  }, null, 2));
}

if (require.main === module) {
  main();
}

module.exports = { SKILL_SPEC, buildTemplate, validateInput };
