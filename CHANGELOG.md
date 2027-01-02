# Changelog
## Unreleased
- 更新 G4 三产品依赖核查、控件适用范围和后续复验顺序。
- 区分警告提示框的说明、图标和可选标题对比度，增加隔离反例。
- 增加浅色警告文字单变量对照，保持产品和共享默认色值不变。
- 增补 PAP 历史空页的来源切换与语言对照，仅限隔离验证。
- 补充 Siftivra 双状态节点中目标提示的全文、语言与礼貌播报核验。
- 补充 Siftivra 状态通知的宿主布局与依赖差异，未修改产品。
- 补充 Rune Kit Core 编辑回调对照，记录暂不替换 Siftivra 搜索框的依据。
- 记录搜索输入隔离替换的焦点和回调差异，不变更公共接口。
- 增加 Siftivra 固定候选的主题角色探针，记录三类边框和浅色警告文字对比度缺口，不修改任何产品色值或组件 API。
- 记录三款产品按同一 Git 提交隔离验证的锁文件、特性与测试范围，未改动产品依赖或发行物。
- 合并产品设计与开发排期，更新三产品依赖差异和原生验收条件。未变更依赖或发行物。
- Add an independent Linux MSRV gate at Rust 1.99.1. Preserve Rust Edition 2024, Rust 1.101.0 full development CI, immutable dependencies and consumer pins. Require the MSRV job in prerelease CI evidence.
- Pin this repository's build and test toolchain to Rust 1.101.0. Keep the minimum Cargo Rust version at 1.99.1 and the Rune revision unchanged.
- Add an optional OpenCode Gallery preview with localized, interactive component examples and headless CPU checks.
- G4.4: add static EmptyState with optional description, localized Gallery stories and headless CPU checks.
- 检查根工作区及四个验证工程的 Rune Git 地址、完整提交和全平台锁来源。冻结候选继续使用原组件版本。
- 可选 Rune 主题声明使用同一提交时，检查锁中的主题版本和来源。

## 0.1.0-rc.1 — development source pre-release candidate
- Inherit the verified G2.2 Button, TextInput, Progress, semantic theme and locale contracts.
- Establish an independent Git-pinned Rust Workspace, hosted three-platform checks, Gallery and a separate native-window smoke workflow.
- Establish synchronized two-consumer version and release controls.
- Native device verification remains incomplete; no production release.
- G3.1: organize the initial facade and dependency-free contracts into public component modules while preserving root APIs.
- Add upstream ControlSize/help delegation, optional input fill-width configuration and checked progress construction/exact measurement completion; expand wrapped Gallery controls.
- Fix Windows UTF-8 visual verifier input/output and require exact 32-case matrix; add non-UTF8 regression test.
- G3.2: introduce additive semantic theme preferences for density, spacing, system text scale, increased contrast, reduced motion and touch targets; delegate to Rune Kit and Rune Cx.
- Expand Gallery with localized interactive controls and 32 opt-in CPU profile stories; preserve reference defaults and the previous 32-story matrix.
- G3.3: pin paired isolated Git candidate workspaces to the same merged G3.2 revision; check both manifests, locks and transitive Git origins in CI without treating the candidate as a release.
- Refresh the real Siftivra source probe; record product theme outline gaps and guard against stale RoamSend verification in the consumer projection. No production product changes.
- G4.1: add typed persistent Notice feedback (five tones, explicit static/polite/assertive policy) over Rune Kit Core Callout; add localized Gallery stories and paired local source probes.
- 文档：统一组件责任、来源快照、验收证据和 G4.2–G5 开发顺序，并补充原生平台复核步骤。
- Add opt-in `GALLERY_INPUT_SAMPLE=1` for synthetic TextInput mode checks in the Gallery. Existing localized reference visuals clear this option.
- Expand the Gallery progress-state control to expose a zero measurement and test state-derived value text, numeric values, accessibility actions and locale changes across the complete lifecycle.
- G4.3: add static, localized, non-interactive StatusBadge over Rune Kit Core Badge and independent three-consumer synthetic Gallery story; production compatibility remains pending.
- G4.3.1: add read-only three-consumer Git manifest/lock audit, exact source and toolchain comparison, and isolated A/B facade compatibility evidence; no production pin or release-gate changes.
- Freeze the actual component, contracts and Gallery Cargo versions at 0.1.0-rc.1; preserve historical 0.1.0 source candidates. Add three-consumer production lock identity tests; pre-release versions cannot pass production validation.
