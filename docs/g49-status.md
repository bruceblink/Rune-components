# G4.9 Siftivra 状态通知的宿主验证

2027-01-02，macOS ARM64，Rust 1.101.0。沿用 [G4.7 的固定来源](g47-search-compatibility.md)，从 G4.6 的隔离副本开始，保留原搜索框。不同于 G4.1 的双组件对照，这次在产品信息流内验证长诊断文本与分页。

1. 在隔离桌面包直接引用与 Rune 同提交的 rune-kit-core。默认特性会新增 rune-highlights，改为 default-features = false 后锁文件仅增加桌面包对已有 rune-kit-core 的直接引用。
2. 仅替换 ui_kit::status_notice 的实现。用 canvas、text 和 accent 构造 PaletteSeed，五种严重程度逐一同名映射。原键和原消息传给 rune_components::notice，使用 NoticeAnnouncement::Polite。实验中遇到无效消息立即报错，不是产品错误恢复方案。
3. 在 long_reasons_and_paging_controls_are_scrollable_at_wide_and_compact_sizes 的首次布局后记录 status-notice 矩形，检查无障碍树存在非空且礼貌播报的状态。执行 `cargo test --offline long_reasons_and_paging -- --nocapture`，再执行 `cargo test --locked --offline`。

深色模式下，1280 × 720 与 960 × 640 的通知高度分别为 82 和 62，均低于原测试的 100 上限。长原因与分页控件仍可滚动访问。665 项通过，1 项忽略。两种尺寸各有两个状态节点，不能由树中存在礼貌播报节点断定目标消息的播报次数。下一步匹配具体消息和语言，再判断是否迁移。未验证原生读屏、视觉等价或生产接入。

## G4.10：按目标消息核对状态节点

在上述隔离副本使用同一锁文件。执行 `cargo test --offline --locked long_reasons_and_paging -- --nocapture`。在两种布局首次渲染后的原断言前增加以下检查，不改变布局或滚动测试：

```rust
let label = runtime.elements().into_iter()
    .find(|e| e.key.as_deref() == Some("status-notice")).unwrap().label.unwrap();
assert!(label.starts_with("Partial · "));
let tree = runtime.accessibility_tree();
let targets: Vec<_> = tree.nodes.iter().filter(|(_, n)| {
    n.role() == rune::rune_a11y::Role::Status && n.label() == Some(label.as_str())
}).collect();
assert_eq!(targets.len(), 1);
assert_eq!(targets[0].1.live(), Some(rune::rune_a11y::Live::Polite));
assert_eq!(targets[0].1.language(), Some("en"));
```

两种尺寸各有两个状态节点，但每次只有一个节点与目标消息全文相同，且标记为礼貌播报和英语。将期望语言临时改为日语时，首个尺寸即因实际值为英语而失败；恢复后两个尺寸均通过。这只证明当前英文示例的离屏语义。不能推断读屏软件实际朗读次数，也不能将默认英语用于其他语言。

## G4.11：PAP 历史快照空结果与来源切换

2027-01-02，macOS ARM64。使用 [G4.5 固定组合](g45-fixed-triad.md)的 PAP 隔离副本，不是当前产品主线。仅使用合成 SQLite 快照。

在 `apps/desktop/rune-du0` 的 `rejected_snapshots_recover_to_an_explicit_empty_page` 关闭前，从空结果切换至合成演示，确认 history-status 消失；切回时仅提示手动刷新，刷新后再检查无旧行、只有一个带标签的 Status、标签为“No global events.”且 Live 为 Polite。另核对该节点的语言为 en，保留原文件字节与关闭检查。

- 原始文本标签通过状态与切换检查，但节点语言是 None。此处仅说明缺少节点级语言，不能据此断言系统读屏失败。
- 在副本中复用演示区 ThemeSpec 和共享 notice，沿用 history-status 键；失败为 Error，其他提示为 Info，均为 Polite。非空页标题不改。执行 `cargo test --offline --locked --features history rejected_snapshots_recover_to_an_explicit_empty_page`，语言及切换断言通过。再执行 `cargo test --offline --locked --features history`，库 36 项、宿主 11 项通过。
- 不改变业务状态机、异步读取、产品依赖或公共接口。没有原生读屏和视觉等价结论，不能以此批准产品迁移。
