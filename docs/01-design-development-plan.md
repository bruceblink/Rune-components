# Rune Components 设计与开发计划

这是唯一的产品设计与开发排期入口。组件库复用三款产品中相同的控件行为，不要求三个产品使用相同页面。**当前仍在 G4。** 同一开发候选已通过固定版本的隔离回归，但三个产品实际依赖不同。当前优先复验新提交，不切换默认依赖，不新增公共 API。

## 2027-01-02 主线核查

- [组件库主线核查点](https://github.com/bruceblink/rune-components/tree/b7d417733e706df6753784bbe4a9a83c9f9062a1)包含六个组件、语义主题和可选 OpenCode Gallery。Rust Edition 2024；完整开发检查使用 Rust 1.101.0；Linux 独立检查最低支持版本 1.99.1。[四项检查均通过](https://github.com/bruceblink/rune-components/actions/runs/53231197264)，但不能替代设备验收。
- [开发源码预发行 v0.1.0-rc.1](https://github.com/bruceblink/rune-components/releases/tag/v0.1.0-rc.1) 只对应 `df45f402049d00b9c6baaa0b568e03cffdf6d947`，不含后加的 EmptyState 和 OpenCode 示例。即使版本字符串相同，也不能把主线当作该发行物。正式版未发布。
- Rune A 为 `080b6271e3f0d3e15b2d7c0a718265217a6a8084`，本库与 Rune Kit Core 固定在此提交。Rune B 为 `32ca207562f0f043d00773373f914f389ac7dc34`，只作为比较对象，不自动升级或降级任何产品。

### 三个产品各自使用什么

- [Siftivra 桌面端](https://github.com/bruceblink/Siftivra/blob/a2ea781f3eee90172a4a664a361f1aeaca42dfcf/apps/desktop/Cargo.lock)：Rune B，未锁定 Rune Kit Core 或本库。先检查搜索输入、状态通知和分隔线、控件边框、必要边框的颜色语义，不接管事件聚合与阅读状态。
- [RoamSend R0 实验](https://github.com/bruceblink/roamsend/blob/e005fd12709cadbe68043d90cf637416cfb29506/experiments/rune-r0/Cargo.lock)：Rune A 和上述预发行提交。Notice 与 Progress 的实验使用不代表真实传输。必须区分计数达到总量和接收方验证完成。
- [Personal Agent Platform（PAP）Rune 桌面候选](https://github.com/bruceblink/personal-agent-platform/blob/0a0a530fcd6dde251ae9773c819d3d2594793266/apps/desktop/rune-du0/Cargo.lock)：Rune A 与旧候选 `0.1.0`，提交 `76f03286c2d715700f2954274367765aee7808b2`。目录名仍含 DU0，但已包含 DU2 只读历史窗口。核对 Notice、切换来源与空结果，不引入生产调度。

三方工具链均固定 1.101.0，不代表依赖相同。按下列顺序，清单最低 Rust 版本分别为 1.100.1、1.99.1、1.100.1。使用包含下列 Git 对象的同级仓库复核：

```sh
python3 scripts/audit_triad_versions.py \
  --siftivra ../Siftivra a2ea781f3eee90172a4a664a361f1aeaca42dfcf \
  --roamsend ../roamsend e005fd12709cadbe68043d90cf637416cfb29506 \
  --pap ../personal-agent-platform 0a0a530fcd6dde251ae9773c819d3d2594793266
```

实测返回 1，依赖不一致，`release_eligible=false`。生产锁验收未执行。新一轮检查前重新固定各仓提交；不替换[历史探针](../integration/README.md)的输入。

## G4 隔离结果及适用范围

- [G4.5 和 G4.13 三产品回归](g45-fixed-triad.md)：统一候选使用 Rune A 和组件提交 `b54c0303bf37f9b1d6757f75b2dfefc94a04cb5e`。G4.5 原版和候选各通过 734 项；G4.13 只复验 Siftivra 和 PAP，两组各通过 713 项。两轮样本重叠，不相加。上述主线与候选的 `crates/`、根清单和锁文件无差异。
- 本次核查的三个产品包与各自最近一次上述实验相比，清单与锁文件均未变。Siftivra 调整了抓取工作线程和预览；PAP 增加历史宿主测试与刷新验证；RoamSend 仅修改归档验证脚本及其测试。旧结果不代表已对这三份新提交运行测试。
- [G4.6、G4.14、G4.15、G4.16 主题](g46-siftivra-theme.md)：保留三类边框。原浅色警告文字为 3.753:1，隔离候选在普通表面为 4.856:1。在带底色的提示框中，该候选作为图标为 4.094:1，说明文字为 13.431:1。当前 Notice 不设标题；若标题使用图标色则不足 4.5:1。另一个标题候选为 4.673:1，尚未批准替换产品色值。
- [G4.7 和 G4.8 搜索输入](g47-search-compatibility.md)：直接替换丢失输入回调，构建前绑定可恢复回调，但焦点标识仍不同。保留 Siftivra 原搜索框。
- [G4.9 至 G4.12 状态显示](g49-status.md)：Siftivra 英文部分结果提示的目标节点唯一；PAP 仅空结果可考虑使用共享通知，保留非空标题；RoamSend 合成进度保持 100% 时，仍能区分待确认与已验证。不能据此认定真实传输或原生读屏通过。

## 已完成的工程范围

- G0 至 G3.0：上游调研、交互实验、独立工作区与锁定依赖。Windows 编码问题的处理见 [G3.1 组件工程](g31-component-engineering.md)。
- [G3.2 主题与演示](g32-theme-gallery.md)、[G3.3 双产品探针](g33-paired-consumers.md)、[G4.1 状态通知](g41-status-notice.md)、[G4.2 控件复核](g42-consumer-controls.md)：保留固定快照结果。主题快捷操作优先复用 IconButton，普通操作不冒充切换状态。
- [G4.3 静态状态标签](g43-triad-status-badge.md)、[G4.3.1 版本审计与后续修正](g431-triad-version-audit.md)、[G4.4 空列表](g44-empty-state.md)、[G4.4.1 隔离复验](g441-rune-compatibility.md)：已有隔离构建和无头证据。保留 A，不把临时依赖替换写成真实产品已升级。

## 下一步和退出条件

1. **G4 收尾：同一候选复验。** 按上面列出的产品提交复跑 Siftivra 桌面测试、PAP 历史测试与刷新验证、RoamSend 归档验证；无变化的场景引用原记录。随后在离屏渲染中分别核对警告说明、图标与底色，记录主题、缩放及取样位置；标题只作对照，不能作为修改现有 Notice 的理由。搜索替换须同时保留宿主焦点标识与输入回调，否则继续用原控件。产品或组件基线变化时，重新固定源码，分别在隔离副本比较原依赖与统一候选 A。记录清单、锁差异、特性、目标平台和命令。三方均需通过锁定构建与上述业务场景回归，确认没有第二份 Rune 类型或默认引入 Gallery 特性。若 Siftivra 在 A 上出现 API 或主题差异，保留 B 的原实现，单独评估适配成本。不得用历史双探针替代第三方结果。
2. **原生验收，可并行。** 按[原生平台手册](native-platform.md)验证窗口、键盘焦点、中文输入法、读屏、高对比度、缩放和实际设备帧耗时。逐平台记录设备、刷新率、样本和异常长帧复验。缺设备标为未执行或受阻；CPU 图像、模拟操作和托管构建不能替代这些结果。
3. **G5 产品接入，尚未完成。** 经各产品单独批准，在候选分支接入真实页面。分别验证搜索编辑与主题、传输失败与验证成功、历史切换后旧结果不覆盖新状态。保存三个应用的构建、原生操作与回退记录。任一失败不切换产品默认依赖。
4. **G5 正式发布，尚未授权。** 按[发布策略](release-policy.md)核验准确提交、三平台完整检查、最低版本、制品及许可证。仅正式发布后使用已有的 `scripts/check_consumer_locks.py` 核验三个真实锁文件的相同正式版本与不可变源码。缺少任一产品证据都不能宣布完成统一接入。回退时三方分别恢复先前已验证的清单和锁，复测同一场景，不覆盖标签。

[架构与数据流](architecture.md)、[组件规格](component-specification.md)、[兼容策略](compatibility-policy.md)和[验收标准](acceptance-standard.md)只规定技术细节，不另设开发顺序。[旧版文档](https://github.com/bruceblink/rune-components/tree/1e16717052330f8ce44dfe41d089d350d8050203/docs)仅供追溯。

## 组件和用户可见结果

- Button 将主次意图、忙碌、禁用和 toggle 状态呈现给 Rune Kit Core。用户能看到控件状态，宿主仍在回调中核验权限和当前业务状态。
- TextInput 由 Rune 管理文字编辑和 IME 会话。用户可输入或读取文字，产品提供 `TextEdit`、字段名称、语言、方向和校验状态。
- Progress 区分 `Unknown`、`Measured` 和 `Verified`。显示达到 100% 不会误示为产品已验证。
- Notice 提供 Info、Success、Warning、Error、Offline 五种可见语气，并独立选择 `Static`、`Polite`、`Assertive` 公告策略。离线文案说明实际影响，不让用户只凭颜色判断。
- StatusBadge 只显示短状态，不主动播报。
- EmptyState 显示空列表标题和可选说明，不代替加载、错误和重试操作。
- Theme 将产品提供的不透明语义颜色和系统偏好映射到 Rune Kit Core。密度和文字大小适配不能绕过系统的对比度或动态效果偏好。

## 责任边界和复用理由

宿主应用持有产品数据、业务状态、授权、异步任务、持久化、文案和基础色板。组件库定义可复用状态，校验字符串或主题输入，把状态映射给 Rune Kit Core，并返回 Rune `El`。Rune 管理布局、绘制、键盘、焦点和编辑会话。

先使用 Rune 和 Rune Kit Core 已有控件，再考虑薄包装。当两个产品的状态语义相同，但宿主重复编写同类的状态到控件映射时，共享 API 可以减少重复并复用状态测试。产品自己的品牌颜色、票据规则、搜索操作、网络请求和文件处理继续由产品实现。组件不创建渲染器、不在帧循环做 I/O，也不包含页面、通知队列或业务流程。

`rune-component-contracts` 保持独立于 Rune。主题适配器留在 `rune-components`，因为目前没有第二个独立复用边界。Gallery 只展示参考映射，不能批准产品视觉。`frame-profile` 只进入 Gallery 或专项检查，不进入默认组件库依赖；Gallery 不请求未使用的上游字体 `test-hooks`。

## 何时新增或暂缓

只有在下列需求条件至少一项成立，且 Rune 与 Rune Kit Core 的现有能力缺口已由源码和行为用例验证后，才提出公共组件。两个产品存在同类稳定状态映射，或一个场景可明确复用于多个产品。薄封装还需保留各自的产品样式和业务责任。只存在于一个消费者的产品流程、未批准的视觉色彩或已由 Rune Kit Core 满足的需求，应留在产品或直接复用上游。

设计依据来自固定产品源码和同一 Rune revision 下的组件测试。新增组件前需证明具体重复被减少，并为状态与错误保留独立测试、Gallery 场景、可访问语义和配对源码探针。用源代码变更和通过的行为用例比较复用结果。组件数量、Gallery 截图数量和源码探针通过都不能单独表示产品已集成。

## 实施责任和失败处理

- 组件维护者固定来源版本，记录差异，设计状态 API，维护两个 crate、Gallery、探针和仓库内验收记录。
- 消费者维护者负责业务状态、授权、数据、产品语言、基础色板及产品界面批准。实际产品迁移需要三个产品分别评审。
- 审查者检查上游复用、接口兼容、无障碍语义、测试和来源范围。缺少已批准的产品语义时保留未完成状态。

本地或托管检查失败后，先记下失败提交、命令、平台和日志。确认失败来自实现、产品快照、测试前提或 runner 后，修正具体问题并重跑受影响的检查。runner 无法分配时记录为环境失败，不能写成检查通过。产品源码变化时，先审查差异并更新配对探针基线，再报告结果。

## 历史证据：Gallery 拆分时的工程改进记录（非当前工具链）

Gallery 已从原先 1525 行的单文件拆分为独立职责模块。`main.rs` 现为 22 行启动与参数分发。主题和消费端数据、控件构建、Notice/场景渲染、交互模拟、原生窗口启动和 benchmark 均有独立源文件。测试移入核心组件和 Notice 测试模块，原有 Gallery 测试保留。当前 Gallery Rust 文件均少于 600 行，函数均不超过 120 行。

验收在 Rust `1.99.1`、macOS ARM64 完成。`cargo fmt --all -- --check`、`cargo clippy --locked --workspace --all-targets --features rune-components-gallery/visual --no-deps -- -D warnings` 和 `cargo test --locked --workspace --features rune-components-gallery/visual -- --test-threads=1` 均通过；workspace 测试为 `35/35`。`python3 scripts/verify_baseline.py --offline`、`python3 scripts/check_candidate_locks.py` 和 Python 脚本单测 `12/12` 通过。

Gallery CPU 视觉复验覆盖本地化 `32` 场景、主题 `32` 场景、Notice `16` 场景和交互 `4` 场景。与拆分前基线相比，`84/84` 张 PNG 字节完全相同，`84/84` 棵 JSON 树结构完全相同。默认 CLI 组合测试通过；`--bench` 输出的 `2250` 条样本在序号、组别和顺序上与基线一致，耗时不作比较。

macOS `27.2.1` ARM64 真窗检查使用带 Metal 和 Accessibility 支持的 Gallery，二进制 SHA-256 为 `620f2545654aa1a2e27ce6bde84f3f994bf0735923cc1fa0ac8362dfa0648ac1`。中文默认场景下，原生标题栏保持独立；AX 操作成功切换密度、切换 Siftivra 与 RoamSend 场景、切换 Kit 与 Wrapped 实现，并读到传输票据字段的辅助说明。该检查只覆盖这次窗口和操作，不代表 IME、VoiceOver、其他平台或设备性能验收，也不代表 G5 产品接入完成。
