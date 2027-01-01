# 兼容策略

## 固定规则

- `compatibility-policy.json` 保存开发版本、组件版本、Rune revision 和消费者源码探针提交。
- Rune 与 Rune Kit Core 必须使用同一个完整 Git revision。
- `rune-component-contracts` 和 `rune-components` 必须使用同一版本和同一不可变源码提交。
- 当前开发候选组件版本为 `0.1.0-rc.1`，正式发布状态为未发布。预发行版本与正式发行状态独立；正式发布清单生成前，不填写已发布组件提交。历史候选保持其原有 `0.1.0` 源码、版本和锁文件。
- 三个产品必须使用同一个正式组件版本和源码提交。升级和回滚需同时核验三个产品。
- 候选锁只记录开发候选，不是生产锁，也不能证明产品已经完成真实接入。
- `verify_baseline.py` 默认检查根工作区和四个验证工程的 Rune 与 Rune Kit Core Git 地址、完整提交及原始 Cargo.lock 中的全平台 Rune 包来源。脚本拒绝重复包和不同来源。可选主题声明存在时，脚本也检查其锁定版本和来源。未声明主题时不要求锁中包含主题。
- 本地验证工程使用当前组件版本。冻结候选使用 `integration/candidate-policy.json` 中的历史版本和提交。脚本继续检查当前平台的 Cargo 依赖图，并核对工具链声明、策略版本和实际 `rustc` 版本。记录目标平台。
- 本库的完整开发 CI 固定 Rust `1.101.0`（`tested_rust_toolchain`）。独立 Linux MSRV 门禁固定 Rust `1.99.1`（`minimum_supported_rust_version`），保持 Cargo `rust-version` 和 Edition 2024 不变。脚本默认要求开发工具链，显式 `--msrv` 才要求最低工具链；两种模式均核验实际 rustc、Cargo、当前组件及本地探针声明、五份原始锁与当前平台依赖图。历史候选不因最低版本调整而改写。此设置不改变产品工具链或 Rune 提交。
- `v0.1.0-rc.1` 已在 `df45f402049d00b9c6baaa0b568e03cffdf6d947` 预发行。后续 main 提交不属于该发行物。开发策略和冻结候选不因预发行自动改变。

## 最低支持版本与验收边界

Rust 2024 Edition 的语言起始版本为 Rust 1.85.0，不等于冻结上游依赖的最低支持版本。2026-12-31 的隔离 Linux x86_64 双版本实验在基线 `55fce5b46922c9359bd40e1a4977c5cef86f55d5` 上验证 Rust 1.99.1、1.101.0 各 44 项工作区测试及 23 项 OpenCode Gallery 测试通过。固定上游 `rune-unicode` 在 Rust 1.85.0 下直接编译出现 11 项错误；纯合同 crate 的临时独立副本降低声明后通过 19 项测试，不构成整个组件库支持 1.85.0 的依据。本次不更改任何 Cargo 最低版本声明。

每次 PR 和 main push 运行独立 Linux MSRV 门禁：合同测试、组件类型检查、Gallery visual、visual/opencode 和 visual/native-perf 类型检查。不重复三平台完整 CI 的 lint、CPU 视觉和设备验收。发布前、冻结依赖变化或支持下限调整时，在最低工具链下补充完整无头测试和适用平台验收。现有 Linux 测试不能证明 Rust 1.99.1 在所有 ARM64 优化配置中无编译器问题；上游记录了部分配置的错误编译风险。任何 MSRV 提升须有独立证据和三消费者影响评估。

## 检查顺序

1. 运行 `rustc -Vv`，记录 Rust 版本、提交信息和目标平台。再在组件工作区运行 `python scripts/verify_baseline.py`，检查 Rune 来源和本地组件依赖图。
2. 运行 `python scripts/check_candidate_locks.py`，检查两个候选 Cargo.lock 使用相同 Rune 和组件提交，并确认该候选不能通过生产检查。
3. 在产品源码快照与策略中记录的探针提交一致且工作树干净时，运行 `python scripts/verify_baseline.py --consumers` 和适用的本地探针测试。Siftivra G3.3 与 G4.1 历史结果绑定 `efebfc344ae18397d2c218ee18735858fd86b619`。G4.2 使用 Siftivra `3a6e84c75670525e16d9d6bfe07bec06c2b6179e` 和 RoamSend PR #9 `a073c577be17219466dcbe7ea9cb049457611735`，已分别通过 `32/32` 和 `4/4` 项本地探针。独立 `theme_toggle` 用例为 `7/7`。深色 separator alpha 从历史源码的 `0.055` 变为 `1.0`，浅色值为 `0.13`。合成后边框对比度见[产品源码验证](../integration/README.md)。
4. 正式发布冻结后，准备批准的发布策略 JSON 和三个真实产品 Cargo.lock。然后调用 `python scripts/check_consumer_locks.py`，按脚本要求传入 Siftivra、RoamSend、PAP 三个锁文件和 `--policy` 发布策略路径。该检查要求组件状态为 `released`，Rune 和组件源码均固定完整 40 位提交，三个产品解析的 Rune 与组件来源完全相同。

在第 4 步的条件满足前，生产锁检查记录为 `NOT_RUN`。不能用候选锁、源码探针、编译通过或少于三个真实产品锁文件代替该检查。

GitHub 提交与本地 Git Bundle 可能有不同提交哈希，但文件树可以相同。产品发布使用远端不可变提交，并记录版本、Rune revision、锁文件摘要、工具链和平台范围。

反向测试必须继续覆盖混用 Rune revision、错误 Git 仓库、重复依赖、组件版本不匹配、未发布状态和未固定的组件提交。对应测试用例见 `scripts/test_consumer_locks.py` 和 `scripts/test_candidate_locks.py`。

设计和阶段顺序见 [设计与开发计划](01-design-development-plan.md)。发布冻结和回滚要求见 [发布策略](release-policy.md)。

## 三产品检查范围

PAP 的 Rune 候选已包含 DU2 只读历史窗口，尚非三方统一接入。现有双锁检查和兼容策略 JSON 继续保持为原有开发证据，不得据此宣称三方生产接入或发布合格。三产品锁检查工具要求完整三方锁文件，并核验 Rune 源/revision、同一已发布组件版本与不可变提交。工具通过仅证明锁文件身份，不证明产品或原生平台验收；三产品生产发布前仍需实际核验各自固定 Rust、CI 和原生平台。隔离验证见 [G4.4.1](g441-rune-compatibility.md)，最新三产品审计与后续顺序见[设计与开发计划](01-design-development-plan.md)。不提前改任何产品 pin。
