# G4.4.1 Rune 版本选择与隔离验证

2026-12-29，组件基线为 [`a9e0f91`](https://github.com/bruceblink/rune-components/commit/a9e0f91cac4cf5b68c76fd009a7b6918bbd2bd3d)。本次保留 Rune A，供组件库和四个验证工程共同使用。产品源码、历史候选和发布状态均未改变。

## 版本选择

| 候选 | 来源与实测范围 | 结论 |
| --- | --- | --- |
| A | [Rune `080b6271e3f0d3e15b2d7c0a718265217a6a8084`](https://github.com/anomalyco/rune/tree/080b6271e3f0d3e15b2d7c0a718265217a6a8084)，URL 为 `https://github.com/anomalyco/rune.git`。根工作区和四个 `integration` 工程中的 Rune 与 Rune Kit Core 使用同一提交。macOS ARM64、Rust 1.99.1 下，44 项 Rust 测试、60 项 Python 测试、112 个 CPU 视觉场景通过。固定旧产品探针分别通过 32/32 和 4/4。 | 保留 A。新产品快照的隔离验证见下文。 |
| 7bc69618 | [Rune `7bc69618bff491f039cac3c5cf192943996d7526`](https://github.com/anomalyco/rune/tree/7bc69618bff491f039cac3c5cf192943996d7526) 比 A 多 894 个提交。先在预发行基线 `df45f402049d00b9c6baaa0b568e03cffdf6d947` 通过 41/41 项测试和严格 Clippy。随后使用 `a9e0f91` 的完整组件、状态约定库和 Gallery 源码复验，44/44 项测试、严格 Clippy、Gallery 构建和 112/112 个 CPU 场景通过。 | 组件工程验证通过。尚未运行三个产品，暂不采用该版本。 |

7bc69618 的检查使用下列命令。当前源码复验可与 G4.4 的组件测试范围直接比较。此前 [G4.3.1 和 G4.3.2](g431-triad-version-audit.md) 中的 B 指较早的 `32ca207`，其历史结果保持有效。

```sh
cargo clippy --locked --offline --workspace --all-targets --features rune-components-gallery/visual --no-deps -- -D warnings
cargo test --locked --offline --workspace --features rune-components-gallery/visual -- --test-threads=1
cargo build --locked --offline -p rune-components-gallery --features visual
```

A 和 7bc69618 均使用 macOS ARM64、Rust 1.99.1。优先选择 A，因为 A 已有三产品隔离验证，7bc69618 目前只有组件工程证据。

使用同一 `a9e0f91` 源码和 `visual` 构建选项比较 A 与 7bc69618。两个版本均通过 112/112 个 CPU 场景。112/112 棵 JSON 树逐字节一致，24/112 张 PNG 逐字节一致，88/112 张存在像素差异。按 RGBA 任一通道变化计，最大差异为 13.007%，出现在 `theme-visual/zh-Hant_roam_light_comfortable.png`。抽查该场景和繁中浅色空状态后，两版文字均可见，布局一致，按钮渐变和字体渲染有差异。此比较不提供产品或原生窗口验收结论。

## 产品已提交的依赖

以下数据直接读取 Git 提交中的文件。三个产品的实际锁仍有差异，版本审计退出码为 1。隔离测试结果不会改变这些锁。

| 产品与提交 | 实际依赖 |
| --- | --- |
| [Siftivra `5652b8a`](https://github.com/bruceblink/Siftivra/commit/5652b8a2f8d32e465c2df9a2de6729f4edad37a0) | 桌面清单使用 `https://github.com/anomalyco/rune` 和 `32ca207562f0f043d00773373f914f389ac7dc34`，使用默认功能。锁中没有 Rune Kit Core 或组件。 |
| [RoamSend `3ddec55`](https://github.com/bruceblink/roamsend/commit/3ddec55a330025e004b01b6aaec3db0bd581dc13) | R0 探针的 Rune 和 Rune Kit Core 固定 A。组件与状态约定库固定 `df45f402049d00b9c6baaa0b568e03cffdf6d947`，版本为 `0.1.0-rc.1`。 |
| [PAP `800468c`](https://github.com/bruceblink/personal-agent-platform/commit/800468c8715e0cf41c09535ec98976b618cf0d89) | DU0 的 Rune、Rune Kit Core 和 `rune-theme-opencode` 固定 A。PAP 使用该提交中的主题图标，其他产品样式由 PAP 维护。组件固定 `76f03286c2d715700f2954274367765aee7808b2`，版本为 `0.1.0`。 |

三份原始 `Cargo.lock` 的 SHA-256 依次为

- Siftivra `a1434246eb072beff47c26b49bba860e3e7b489242e5602cf2bf798e37ea5923`
- RoamSend `b6281698abbfb756b5dc7b19e7f8db4d1a99684bdf1c5af686e9e7e2fcf25be8`
- PAP `c2945b84356fdad3fde75aa7725d70753e06dccd98d58e38452d6cf984c9debd`

从已有本地仓库审计上述提交

```sh
python3 scripts/audit_triad_versions.py \
  --siftivra ../Siftivra 5652b8a2f8d32e465c2df9a2de6729f4edad37a0 \
  --roamsend ../roamsend 3ddec55a330025e004b01b6aaec3db0bd581dc13 \
  --pap ../personal-agent-platform 800468c8715e0cf41c09535ec98976b618cf0d89
```

## 隔离构建与测试

环境为 macOS ARM64。先检查各仓库的分支、工作树和远端，再用 `git archive` 解出固定提交。PAP 旧工作树有未提交改动，未用于构建。Siftivra 使用 Rust 1.100.1；RoamSend R0 使用 Rust 1.99.1；PAP 使用 Rust 1.100.1。各工程均核对 `rustup run stable rustc -Vv` 和目录内的 `rustc -Vv`。

Siftivra 临时清单只将 Rune URL 和提交改为 A。RoamSend 和 PAP 保留原有 Rune 功能，临时指向同一份组件源码快照，版本为 `0.1.0-rc.1`。快照由 `df45f40` 加入当前两个 crate 的源码构成，与 `a9e0f91` 的源码摘要一致。通过离线 `cargo metadata` 生成临时锁，不手改锁。三个临时锁中的 Rune 均为 A，RoamSend 和 PAP 的 Rune Kit Core 也为 A。Siftivra 未新增组件依赖。

每个临时目录分别运行下列命令，测试不打开窗口

```sh
cargo fmt --all -- --check
cargo check --locked --offline --all-targets
cargo test --locked --offline -- --test-threads=1
```

| 临时工程 | 检查 | 测试 |
| --- | --- | --- |
| Siftivra `apps/desktop` | 通过 | 549 通过，1 项默认忽略 |
| RoamSend `experiments/rune-r0` | 通过 | 21/21 |
| PAP `3702f3f` 的 `apps/desktop/rune-du0` | 通过 | 23/23 |
| PAP `800468c` 的 `apps/desktop/rune-du0` | 通过 | 24/24 |

Siftivra 的忽略项另用 3000 行合成数据通过 1/1。设置 `SIFTIVRA_S3_FEED_FIXTURE` 为生成的 JSON 文件后运行

```sh
work_dir=$(mktemp -d)
python3 scripts/performance/generate_feed_fixture.py --rows 3000 --output "$work_dir/s3-feed.json"
SIFTIVRA_S3_FEED_FIXTURE="$work_dir/s3-feed.json" cargo test --locked --offline \
  --manifest-path apps/desktop/Cargo.toml s3_synthetic_feed_external -- --ignored
```

这些结果覆盖本机编译、无头测试和指定数据用例。没有执行产品原生窗口、真实输入法、屏幕阅读器、GPU 或设备性能验收。未修改产品锁、候选标签和正式发布资格。G5 仍需三个产品使用同一已发布组件版本，并完成各自验收。
