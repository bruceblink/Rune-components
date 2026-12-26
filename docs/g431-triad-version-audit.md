# G4.3.1：三消费者版本身份与隔离编译

日期：2026-12-26。状态：版本差异核验完成，统一候选仍未达到发布条件。继承 [G3.3](g33-paired-consumers.md) 和 [G4.3](g43-triad-status-badge.md)，不重复既有 Gallery 视觉矩阵。所有测试仅在独立源码快照内进行。

## 1. 核对真实版本

- Rune Components [main](https://github.com/bruceblink/rune-components/tree/ad737fc9be82bda3a14175081ef9da32b34e2dd4) `ad737fc9be82bda3a14175081ef9da32b34e2dd4`：Rune 与 Rune Kit Core 固定在 `080b6271e3f0d3e15b2d7c0a718265217a6a8084`，Rust 1.99.1；组件和合同 0.1.0 未发布。已合并 [G4.3 PR #5](https://github.com/bruceblink/rune-components/pull/5)，[main CI](https://github.com/bruceblink/rune-components/actions/runs/51817066456) 完成。
- Siftivra [main](https://github.com/bruceblink/Siftivra/tree/cd1cd0cd8ab50260bab3f62111b48c4df70dc390) `cd1cd0cd8ab50260bab3f62111b48c4df70dc390`：其独立 `apps/desktop/Cargo.toml` 和锁使用 `https://github.com/anomalyco/rune`（无 `.git`）及 `32ca207562f0f043d00773373f914f389ac7dc34`，默认 feature，Rust 1.100.1。锁中没有 rune-kit-core、rune-components 或 rune-component-contracts，不能视为组件接入。
- RoamSend [main](https://github.com/bruceblink/roamsend/tree/7113595c978ca6b14d7588fc995506eceeb27470) `7113595c978ca6b14d7588fc995506eceeb27470`；核验 [PR #12](https://github.com/bruceblink/roamsend/tree/f6684d05d31f81e5ad526df0cb7c62339c8f4b71) 固定 `f6684d05d31f81e5ad526df0cb7c62339c8f4b71` 的 Rune R0 独立探针。Rune 源为 `https://github.com/anomalyco/rune.git`、`080b6271e3f0d3e15b2d7c0a718265217a6a8084`，组件及合同固定 `bc7a5291bcbfc8a2a7564adae6aaf68c41b417f2`，Rust 1.99.1。[PR #17](https://github.com/bruceblink/roamsend/tree/84acf346aac8ecbd1b3f16f3e4df6b1960cd5cbc) `84acf346aac8ecbd1b3f16f3e4df6b1960cd5cbc` 的三个 Cargo/工具链文件 Git blob 与此一致。
- PAP [main](https://github.com/bruceblink/personal-agent-platform/tree/4808af66ba0225041a1329fe85ff165cbae80737) `4808af66ba0225041a1329fe85ff165cbae80737` 已包含 Rune DU0 合成客户端。其 Rune 原始 URL 与 revision 同 RoamSend，组件及合同固定 `76f03286c2d715700f2954274367765aee7808b2`，继承仓库根 Rust 1.100.1。[PR #83](https://github.com/bruceblink/personal-agent-platform/tree/72f01eb7dfb5bf1009b677ef284954562001a2a8) `72f01eb7dfb5bf1009b677ef284954562001a2a8` 三个 Cargo/工具链文件 Git blob 与 main 一致，仍是未合并候选。

RoamSend 与 PAP 的直接 Rune feature 均为关闭默认 feature，并启用 `accessibility`、`cpu-boot`、`embedded-fonts`、`metal-backend`、`png`、`test-hooks` 和 `tooling`。Siftivra 使用不同默认 feature 集合。不同消费者允许按用途选择功能；共同 Git source 必须保持一致。

本次锁内 Rune 系列包分别为 Siftivra 56 个、RoamSend 53 个、PAP 53 个，其中 48 个非核心必需名称在多个锁中出现且实际身份不同。比较原始 Cargo source 名称、版本和完整 revision；不将 URL 有无 `.git` 归一化为同一依赖身份。

## 2. 可重复版本审计

新增 [audit_triad_versions.py](../scripts/audit_triad_versions.py)。从三个已经取得固定 Git commit 的本地仓库读取已提交的 Cargo.toml、Cargo.lock 和最近的 rust-toolchain.toml，即使工作副本被修改也不会把未提交文件当证据。输出每个文件 SHA-256、所有 Rune 包 Cargo source、直接依赖声明/feature、工具链和差异。不下载或改变消费者，未授权时不执行迁移。

```bash
python3 scripts/audit_triad_versions.py \
  --siftivra ./source/Siftivra cd1cd0cd8ab50260bab3f62111b48c4df70dc390 \
  --roamsend ./source/roamsend f6684d05d31f81e5ad526df0cb7c62339c8f4b71 \
  --pap ./source/personal-agent-platform 4808af66ba0225041a1329fe85ff165cbae80737
```

将示例路径替换为实际仓库路径。退出码：0 表示已审计的共同锁身份一致；1 表示存在差异；2 表示输入不满足本工具的约束。即使为 0，输出仍包含 `release_eligible: false`，表示不是发布验收。工具只适用于当前三个单包工作区；不自行推导任意 Cargo workspace、继承依赖或 patch/replace。报告直接声明的 feature，不推断所有平台实际 feature closure。原双消费者生产门禁和旧候选锁不变。

实际执行结果为退出 1：Siftivra 缺少三个组件相关包；Rune source 不同；RoamSend 与 PAP 的组件及合同版本号相同但提交不同；工具链不同。锁文件 SHA-256：

- Siftivra：`a1434246eb072beff47c26b49bba860e3e7b489242e5602cf2bf798e37ea5923`。
- RoamSend：`90b0d16297062e4c9cd5b7f2eed410d13f7ce7cb793d3a43b7365045c9900bd8`。
- PAP：`c2a6a751247d4ea3e06fd4bad48692624e2c52ff7fba752a28d209bc3768b05c`。

实际 Python 脚本单测 25/25（包括新增 13 项），新增用例在 Python 优化模式也通过 13/13。验证包括包重复、分支 pin、同版本不同 source、组件合同不一致、共享传递包差异、可选包差异、缺失消费者、工具链变化、Git blob 与脏工作树隔离等。原 `verify_baseline.py --offline`、`check_candidate_locks.py` 及 Rustfmt 通过。

## 3. 隔离比较候选 A 与 B

实际环境 macOS ARM64，Rust 1.100.1（`20ddd01716a87c0fcf06ae4752d85a4abc15bcdf`），使用已经缓存的两个真实 Rune Git revision，无其他替换依赖。

**A：组件当前固定 Rune `080b6271e3f0d3e15b2d7c0a718265217a6a8084`。** G4.3 已通过 Rust 1.99.1 的全量组件工程验收。本次只增加 Rust 1.100.1 与原锁的编译交叉验证：

```bash
cargo +1.100.1 check --locked --offline -j2 -p rune-components
```

实际成功。没有修改 manifest、锁、组件 API 或产品。该结果只证明当前 facade 可以使用更高工具链编译，不证明 Siftivra 可降级到 A。

**B：Siftivra 的 Rune `32ca207562f0f043d00773373f914f389ac7dc34`。** 从上述 Rune Components main 独立重新解出完整工作区，把根 workspace manifest 中 Rune 与 Rune Kit Core 的 URL 和 revision 同时改成 Siftivra 的实际原始 URL/完整 revision。执行 `cargo +1.100.1 update --offline`，实际失败：

```text
package rune-components-gallery depends on rune with feature test-hooks
but rune does not have that feature
```

上游 080b… 的 `crates/rune/Cargo.toml` 明确为 `test-hooks = ["rune-text/test-hooks"]`；32ca… 顶层不再导出此 feature。两版本已经分别有 `test-support`，其展开为 full-runtime、rune-el/test-support 和 rune-runtime/test-support，不能机械地将 feature 改名后视为测试等价。RoamSend、PAP 同样请求已消失的 feature。完整 B 仍阻塞。

为区分 facade API 与 Gallery/产品 feature 缺口，另建立一个**仅包含 contracts 和 components 的隔离工作区**，同样保留 Siftivra URL 和 revision。只在此 facade 探针中移除 Gallery 的 workspace 成员关系而不修改其源码或测试；绝不将这个裁剪工作区视为完整 B。重新解析 `cargo +1.100.1 update --offline` 后，`cargo +1.100.1 check --locked --offline -j2 -p rune-components` 实际通过。随后执行 `cargo +1.100.1 test --locked --offline -j2 -p rune-components -p rune-component-contracts`（CARGO_PROFILE_TEST_DEBUG=0、CARGO_INCREMENTAL=0），实际 22/22：1 项 Notice、15 项消费者合同、3 项偏好和 3 项主题映射。探针锁文件 SHA-256 为 `dcaa164f069ebf4719d384703b20b2d01bcb04dacbb2543bdf3b6f393fe76c89`。说明原 facade 源码的 Rust 类型、API 和主题入口可以在 B 的依赖解析下编译，已有合同和主题映射通过该范围测试。不代表 Gallery 语义/视觉、生命周期或产品原生验收。

复现 B 时应使用 `git archive ad737fc9be82bda3a14175081ef9da32b34e2dd4` 解出两份隔离副本，而不是编辑真实消费仓库或组件主分支。A 的已锁编译和 B 的 facade 编译都是主机编译证据。测试 feature 的替换须逐用例找到实际 API 对应及验证原断言，不能删除 Gallery 检查换取新的工作区通过。

## 4. 后续迁移决策

1. 保持 A 为当前组件开发基线；统一候选未批准。A 在两工具链下的 facade 编译成功，不意味着三消费者应降级到 A。
2. B 是值得继续研究的统一候选。先比较被移除 test-hooks 对 Gallery、RoamSend/PAP 真实测试 API 的具体影响及 headless、主题、生命周期能力差异。保留各自独立的行为验收。不得仅以 test-support 名称相似代替。
3. 在 B 的完整工作区与三个冻结消费快照中依次生成候选锁、实际编译并验证原有验收。按原生平台手册补充窗口、IME、辅助技术、显示/GPU 与生命周期证据。只有统一版本、不可变源、实际行为和具体产品均完成验收后才启用 G5 三方正式发布门禁。
4. 本次不更改任何消费者代码、在途 PR、主线版本、历史双锁或正式发布规则。三消费者仍未完成生产接入；不发布。
