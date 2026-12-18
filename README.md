# Safe Over-the-Air (OTA) Updates and Force-Upgrade Version Gates (Cập nhật Over-the-Air (OTA) An toàn và Cổng Bắt buộc Nâng cấp Phiên bản)

> **Category / Danh mục:** Mobile, Desktop & Extensions | **Repository:** `vbc-official/mob-ota-updates-feature-gating` | **License:** MIT

- **EN:** Designs safe Over-the-Air JS/asset update pipelines and minimum-version force-upgrade gates with rollback protection and native binary compatibility checks.
- **VI:** **Cập nhật Over-the-Air (OTA) An toàn và Cổng Bắt buộc Nâng cấp Phiên bản** - Thiết kế luồng cập nhật OTA JS/tài nguyên an toàn và cổng kiểm tra phiên bản tối thiểu bắt buộc nâng cấp kèm bảo vệ rollback và kiểm tra tương thích native binary.

---

## 1. Overview & Core Capabilities / Tổng quan & Chức năng

This bilingual SEO skill equips AI agents and practitioners with a complete, repeatable execution workflow for **Safe Over-the-Air (OTA) Updates and Force-Upgrade Version Gates** (**Cập nhật Over-the-Air (OTA) An toàn và Cổng Bắt buộc Nâng cấp Phiên bản**):
1. **Input Schema Enforcement / Kiểm tra đầu vào:** Validates 4 required input fields before execution begins.
2. **Structured 5-Step Workflow / Quy trình 5 bước chuẩn:** Guides execution from discovery and standards checks through final deliverable generation.
3. **Guardrails & Quality Gate / Kiểm soát chất lượng:** Enforces domain rules, highlights common failure modes, and provides a 4-item verification checklist.

## 2. When to Use & Sample Prompts / Khi nào sử dụng & Câu lệnh mẫu

- Configuring EAS Update, Shorebird, or custom OTA bundles for rapid bug fixes.
- Implementing soft-update prompts and hard force-upgrade screens for breaking API changes.
- Preventing native crashes caused by shipping JS bundles to incompatible native binaries.

**Sample Prompts (EN / VI):**
- *"Use `mob-ota-updates-feature-gating` to execute Safe Over-the-Air (OTA) Updates and Force-Upgrade Version Gates for my current project."*
- *"Áp dụng skill `mob-ota-updates-feature-gating` (Cập nhật Over-the-Air (OTA) An toàn và Cổng Bắt buộc Nâng cấp Phiên bản) cho dự án hiện tại và xuất checklist nghiệm thu."*
- *"Generate the required input template and verification checklist for Safe Over-the-Air (OTA) Updates and Force-Upgrade Version Gates."*

## 3. Core Principles & Standards / Nguyên tắc & Tiêu chuẩn

- Tie every OTA update strictly to an immutable native runtimeVersion / binary fingerprint.
- Never use OTA updates to bypass App Store or Play Store review of major new capabilities or native code changes.
- Always include automatic rollback on crash-loop detection after an OTA bundle applies.

## 4. Required Inputs / Dữ liệu đầu vào

| Input Field | Requirement & Format |
| :--- | :--- |
| **OTA Platform** | EAS Update, Shorebird (Flutter), or self-hosted bundle server. |
| **Versioning Scheme** | SemVer app version, build number, and runtimeVersion policy. |
| **Remote Config Source** | Endpoint or Firebase Remote Config returning min_supported_version and latest_version. |
| **Rollout Strategy** | Staged percentage rollout, channel mapping (prod/staging), and emergency kill switch. |

**Sample JSON Payload (`input.json`):**
```json
{
  "OTA Platform": "<EAS Update, Shorebird (Flutter), or self-hosted >",
  "Versioning Scheme": "<SemVer app version, build number, and runtimeVer>",
  "Remote Config Source": "<Endpoint or Firebase Remote Config returning min>",
  "Rollout Strategy": "<Staged percentage rollout, channel mapping (prod>"
}
```

## 5. Step-by-Step Workflow / Quy trình thực hiện từng bước

### Step 1: Enforce Runtime Version Compatibility
  - Configure runtimeVersion policy (e.g., fingerprint or native-build-hash) so JS/Dart patches only target matching binaries.
  - Separate release channels (preview, staging, production) to prevent test bundles from reaching prod users.

### Step 2: Implement Startup Fetch and Safe Apply Policy
  - Download OTA bundles in the background and apply on next cold restart (or prompt user) instead of mid-session swaps.
  - Configure fallback timeouts (e.g., <= 3s) so slow networks never block app launch.

### Step 3: Build Minimum-Version Gate and Kill Switch
  - Fetch remote version config on launch/resume comparing current SemVer against min_required_version.
  - Render a non-dismissible Force Update screen linking to App Store / Play Store when below minimum.

### Step 4: Add Crash-Loop Detection and Rollback
  - Mark an applied OTA update as healthy only after the app survives past initial render and auth hydration.
  - Automatically revert to the embedded binary bundle if launch crashes twice consecutively.

### Step 5: Verify Native-Change Guardrails in CI
  - Block OTA publish workflows in CI if native ios/ or android/ files or native dependencies changed.
  - Test forced-upgrade UX and OTA rollback with simulated broken bundles in staging.

## 6. Rules, Formulas & Guardrails / Quy tắc & Định mức kiểm soát

- SemVer comparison must compare major, minor, and patch integers numerically (never lexicographically: '1.10.0' > '1.9.0').
- OTA launch check timeout must be <= 3,000 ms to avoid cold-start degradation.
- Any change to native dependencies, permissions, or Info.plist/AndroidManifest requires a full store binary release.

## 7. Common Pitfalls & Verification Checklist / Lỗi thường gặp & Checklist nghiệm thu

### Common Pitfalls to Avoid
- [!] Comparing version strings alphabetically so '1.10.0' is treated as older than '1.2.0'.
- [!] Applying an OTA bundle immediately on launch with an infinite timeout, leaving offline users stuck on splash.
- [!] Publishing an OTA bundle that references a newly added native module not present in older store binaries.

### Verification Checklist
- [ ] Runtime-versioned OTA channel configuration with CI native-change guard.
- [ ] SemVer-safe soft/force-upgrade gate backed by remote config.
- [ ] Crash-loop rollback mechanism and embedded fallback verification.
- [ ] Documented emergency rollback and staged rollout runbook.

## 8. Installation & Repository Layout / Hướng dẫn Cài đặt & Cấu trúc Kho

### Quick Install / Cài đặt nhanh
```bash
git clone https://github.com/vbc-official/mob-ota-updates-feature-gating.git
```

- **Antigravity Plugin:** Copy this repository into `%USERPROFILE%\.gemini\config\plugins\mob-ota-updates-feature-gating` (Windows) or `~/.gemini/config/plugins/mob-ota-updates-feature-gating` (macOS/Linux).
- **Standalone Skill (Antigravity / Claude Code / Codex / Cursor / Gemini CLI):** Copy `skills/mob-ota-updates-feature-gating/` into `.agents/skills/mob-ota-updates-feature-gating` or `.claude/skills/mob-ota-updates-feature-gating`.

### Repository Layout / Cấu trúc tệp
```text
mob-ota-updates-feature-gating/
├── SKILL.md                              # Bilingual EN/VI agent instruction specification
├── skills/mob-ota-updates-feature-gating/SKILL.md         # Plugin-compatible skill path
├── plugin.json                           # Antigravity plugin manifest
├── README.md                             # Bilingual EN/VI user & SEO guide
└── assets/icon.svg
```

## License / Giấy phép

MIT License - Copyright (c) 2026 Vietnam Enterprise Community Development Co., Ltd. (VBC).
