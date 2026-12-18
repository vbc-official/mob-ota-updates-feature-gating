---
name: mob-ota-updates-feature-gating
description: >-
  Use when: Configuring EAS Update, Shorebird, or custom OTA bundles for rapid bug fixes. Designs safe Over-the-Air JS/asset update pipelines and minimum-version force-upgrade gates with rollback protection and native binary compatibility checks. Produces: Runtime-versioned OTA channel configuration with CI native-change guard. | Kích hoạt khi cần: Cập nhật Over-the-Air (OTA) An toàn và Cổng Bắt buộc Nâng cấp Phiên bản - Thiết kế luồng cập nhật OTA JS/tài nguyên an toàn và cổng kiểm tra phiên bản tối thiểu bắt buộc nâng cấp kèm bảo vệ rollback và kiểm tra tương thích native binary..
---

# Safe Over-the-Air (OTA) Updates and Force-Upgrade Version Gates (Cập nhật Over-the-Air (OTA) An toàn và Cổng Bắt buộc Nâng cấp Phiên bản)

> **Language Rule / Quy tắc ngôn ngữ:** Respond in the user's language (English or Vietnamese) or bilingually when requested.
> **Category / Danh mục:** Mobile, Desktop & Extensions | **Repository:** `vbc-official/mob-ota-updates-feature-gating`
> **VI Summary:** Thiết kế luồng cập nhật OTA JS/tài nguyên an toàn và cổng kiểm tra phiên bản tối thiểu bắt buộc nâng cấp kèm bảo vệ rollback và kiểm tra tương thích native binary.

## 1. When to Use / Khi nào kích hoạt
- Configuring EAS Update, Shorebird, or custom OTA bundles for rapid bug fixes.
- Implementing soft-update prompts and hard force-upgrade screens for breaking API changes.
- Preventing native crashes caused by shipping JS bundles to incompatible native binaries.

## 2. Core Principles & Standards / Nguyên tắc & Tiêu chuẩn
- Tie every OTA update strictly to an immutable native runtimeVersion / binary fingerprint.
- Never use OTA updates to bypass App Store or Play Store review of major new capabilities or native code changes.
- Always include automatic rollback on crash-loop detection after an OTA bundle applies.

## 3. Required Inputs / Dữ liệu đầu vào
| Input Field | Requirement & Format |
| :--- | :--- |
| **OTA Platform** | EAS Update, Shorebird (Flutter), or self-hosted bundle server. |
| **Versioning Scheme** | SemVer app version, build number, and runtimeVersion policy. |
| **Remote Config Source** | Endpoint or Firebase Remote Config returning min_supported_version and latest_version. |
| **Rollout Strategy** | Staged percentage rollout, channel mapping (prod/staging), and emergency kill switch. |

## 4. Step-by-Step Workflow / Quy trình thực hiện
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

## 5. Rules, Formulas & Guardrails / Quy tắc kiểm soát
- SemVer comparison must compare major, minor, and patch integers numerically (never lexicographically: '1.10.0' > '1.9.0').
- OTA launch check timeout must be <= 3,000 ms to avoid cold-start degradation.
- Any change to native dependencies, permissions, or Info.plist/AndroidManifest requires a full store binary release.

## 6. Common Pitfalls & Verification Checklist / Lỗi thường gặp & Checklist nghiệm thu
### Common Pitfalls to Avoid
- [!] Comparing version strings alphabetically so '1.10.0' is treated as older than '1.2.0'.
- [!] Applying an OTA bundle immediately on launch with an infinite timeout, leaving offline users stuck on splash.
- [!] Publishing an OTA bundle that references a newly added native module not present in older store binaries.

### Verification Checklist
- [ ] Runtime-versioned OTA channel configuration with CI native-change guard.
- [ ] SemVer-safe soft/force-upgrade gate backed by remote config.
- [ ] Crash-loop rollback mechanism and embedded fallback verification.
- [ ] Documented emergency rollback and staged rollout runbook.
