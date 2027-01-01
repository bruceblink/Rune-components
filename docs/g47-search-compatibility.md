# G4.7 Siftivra 搜索输入的隔离替换实验

2027-01-02，macOS ARM64，Rust 1.101.0。结论：保留产品搜索框。共享控件能写入文本，但直接替换改变焦点标识，且挂在外层的输入回调未触发。不能据此迁移产品依赖。

## 复验方式

沿用 [G4.6](g46-siftivra-theme.md) 的隔离候选和锁文件，复制为对照与实验两份，不操作产品工作树。Siftivra 源码为 `00e10879dffdd18a512bcca1d285f04fca74e41f`，Rune 为 `080b6271e3f0d3e15b2d7c0a718265217a6a8084`，Rune Components 为 `b54c0303bf37f9b1d6757f75b2dfefc94a04cb5e`。

1. 对照组保留原搜索框。实验组仅在测试构建中让 G4.6 的 semantic 函数对当前 crate 可见。在 apps/desktop/src/ui_sidebar.rs 的 search_field 中用 [input_with_config](../crates/components/src/text_input.rs) 替换 text_field。使用可编辑模式、Fill 宽度、原键 global-search、原标签及占位文字。将 filter_text 编辑绑定传入构造函数，保留原有外层尺寸和 on_input_change 回调。使用已通过严格校验的深色必要边框构造 Kit，不将其视为浅色主题验收。
2. 在实验副本的 apps/desktop 运行 `cargo test --locked --offline --bin siftivra-desktop`。663 项通过、2 项失败、1 项忽略。原对照组 G4.6 为 665 项通过、1 项忽略。失败项为 restricted_tab_order_reaches_theme_toggle_then_search 和 light_workspace_navigation_is_reachable_by_keyboard。两个测试都预期焦点键 global-search，实际为 input。
3. 单独比较回调：在两份副本的搜索 on_input_change 入口各加入从零开始的原子计数器。在上述受限键盘测试到达搜索框后、原焦点断言前，记录焦点，向 Rune 离屏运行时粘贴“中文 ABC”，推进一帧，核对 filter_text.text 和计数。单独运行 `cargo test --locked --offline --bin siftivra-desktop restricted_tab_order_reaches_theme_toggle_then_search -- --nocapture`，避免其他测试干扰计数。

两组文本均为“中文 ABC”。对照组回调 1 次，实验组 0 次。因此仅验证文本内容会漏掉宿主行为差异。不能把外层键等同于内部编辑节点的焦点键。下一步先在隔离环境验证 Rune Kit Core 的编辑节点能否接收稳定标识和宿主变化通知，不删除原焦点断言，不扩大公共 API。未验证原生输入法、布局等价或真实用户操作。
