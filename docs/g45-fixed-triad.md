# G4 三产品固定候选隔离复验（2027-01-02）

本次只比较产品原始依赖与同一个开发提交，未修改任何产品仓库。候选不是新发行物。原始锁仍不一致，不能通过正式接入检查。

## 固定输入与结果

基于 macOS ARM64（aarch64-apple-darwin）、Rust 1.101.0。三个仓库均核对本机 HEAD 与远端 main 一致后，用 git archive 分别导出原版与候选副本。产品代码不变。以下包数量来自 Cargo.lock 全部条目，特性来自当前目标的 Cargo 依赖树。

- RoamSend：`aad6d4188a848128d0745f945ca5c88514e8efaf`，`experiments/rune-r0`。原版组件与状态约定来自 `df45f402049d00b9c6baaa0b568e03cffdf6d947`。77 → 77 个包，仅替换两个组件包的来源。两组各 24 项通过，覆盖共享 Notice 终态与 Progress 合成状态切换，区分进度达到总量和确认完成。不是实际文件传输。
- Personal Agent Platform：`d53903eff8149b48825ac430a150332307aa8e11`，`apps/desktop/rune-du0`。原版使用 `76f03286c2d715700f2954274367765aee7808b2` 的 0.1.0。117 → 117 个包，替换两个组件包，保留应用原有 OpenCode 主题。启用 history 后两组各 36 + 11 项通过，覆盖只读空快照、切换来源后丢弃迟到成功和失败，不涉及生产监督器。
- Siftivra：`00e10879dffdd18a512bcca1d285f04fca74e41f`，`apps/desktop`。原版不依赖组件库。Rune 从 `32ca207562f0f043d00773373f914f389ac7dc34` 改到 A 后，220 → 224 个包。以名称、版本和来源为单位，移除 57 个旧身份，引入 61 个新身份，新增包名仅 rune-headless、rune-kit-core、rune-components、rune-component-contracts。两组各 663 项通过，包含历史搜索查询状态与明暗主题控件对比度。均忽略 1 项需要外部合成样本的 s3_synthetic_feed_external。未把原有界面换成共享控件。

两组各通过 734 项，按产品比对通过的测试名称集合一致。三份候选锁各只有一个 Rune 和一个 Rune Kit Core，均来自 A，没有 rune-components-gallery。每个产品的 Rune 特性与自己的原版相同，不同产品之间不必相同。特别是 Siftivra 保留默认特性和 native-file-dialog，不用删减特性来换取通过。

## 复验步骤

1. 在各原始副本对应目录运行下列锁定命令。两种配置分别使用独立的 CARGO_TARGET_DIR。测试设置 CARGO_PROFILE_TEST_DEBUG=0 和 CARGO_PROFILE_DEV_DEBUG=0，使用普通测试配置而非 release。
2. 在候选副本的 Cargo.toml 中，保留原有 Rune 特性，仅将 Rune 统一为 `https://github.com/anomalyco/rune.git` 的 `080b6271e3f0d3e15b2d7c0a718265217a6a8084`。替换或添加直接依赖 rune-components 和 rune-component-contracts，二者均使用 `https://github.com/bruceblink/rune-components.git`、`rev = "b54c0303bf37f9b1d6757f75b2dfefc94a04cb5e"`、`version = "=0.1.0-rc.1"`。在副本运行一次 cargo tree 更新依赖锁，不编辑锁文件。
3. 对候选副本重复锁定命令。PAP 的每条命令另加 `--features history`。离线运行要求已缓存对应 Git 提交与依赖。

```sh
cargo tree --offline --locked -f '{p} {f}'
cargo test --offline --locked
```

## 验收边界

本轮不替代原生键盘、输入法、读屏、设备帧耗时或三平台验收。保留产品当前默认依赖，尤其不能把声明组件依赖视为完成 Siftivra 搜索输入和三类边框语义的实际接入。

## G4.13 两个消费者更新后的隔离复验

2027-01-02，macOS ARM64，Rust 1.101.0。沿用上文候选 A。两个桌面包原始 Cargo.toml 和 Cargo.lock 均与 G4.5 逐字节相同。对以下固定源码分别导出独立副本，先用原始依赖，再仅在副本切换到 A，按上文命令核对依赖和测试。

- Siftivra `454ffcb6070b193a412791d6e0bf9abad85658cc`。桌面包变化仅涉及 crawler_batch.rs 和 crawler_outcome.rs。原版和候选各通过 664 项，均忽略 s3_synthetic_feed_external。包数 220 → 224，移除 57 个旧身份、加入 61 个新身份。
- Personal Agent Platform `a6a3ce3f3679a9ad3bb15dc677a30aa3807981fc`。Rune 桌面包变化仅涉及 README.md 和 history_host_tests.rs。两组命令均加 `--features history`，各通过 36 项库测试和 13 项宿主测试，均忽略 full_page_refresh_timings。包数 117 → 117，替换两个组件包的身份。
- RoamSend 仍为上文固定提交，沿用已有结果，不计入本轮测试数。

两组各通过 713 项，同一产品的通过用例名称一致。Rune 特性未变，每份候选锁只有一份 Rune 和 Rune Kit Core，未引入 Gallery。上述改动没有直接修改既有控件实现，未重跑控件替换实验。[搜索焦点](g47-search-compatibility.md)和[浅色警告文字对比度](g46-siftivra-theme.md)仍有差异。未修改产品依赖，不代表原生或迁移验收。
