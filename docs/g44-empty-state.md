# G4.4 静态空列表提示

## 来源与差距

Siftivra `814ddca` 的 `apps/desktop/src/ui_layout.rs` 在列表为空时显示标题和可选说明。`ui_detail_components.rs` 另有选择文章的提示。Siftivra 根据筛选、加载和失败状态选择不同文案。PAP `3702f3f` 的 `apps/desktop/rune-du0/src/pages.rs` 在任务、事件和资源数据为空时显示宿主提供的文字。以上源码均通过 `git show` 读取，产品工作区未修改。

Rune Kit Core `080b627` 的 `containers/callout.rs` 提供标题、说明和静态 `note`，同时默认绘制带边框的提示框。空列表需要无边框的文字布局，因此组件复用 Rune `col`、`text` 和 Kit 文字样式与颜色。组件不复制产品状态判断，也不提供操作控件。

## 用例与验证

宿主可以只提供标题，也可以提供标题和说明。组件拒绝空白 key、标题和已提供的说明。Gallery 使用合成的文章与任务示例，覆盖英语、简体中文、繁体中文和日语，以及亮暗主题。窄屏场景检查文字边界、换行和静态辅助语义。

- `cargo test --locked -p rune-components-gallery --features visual tests_empty_state` 检查真实 Runtime 的辅助树、语言、几何和输入校验。
- `cargo build --locked -p rune-components-gallery --features visual` 后，运行 `python scripts/run_empty_state_visual.py target/debug/rune-components-gallery`，检查 16 个无头 CPU 场景的像素尺寸、文字边界和语义。脚本需要 Pillow。

## 范围

此组件只显示宿主已判定的静态空列表。加载、错误、无权限、重试和其他操作由宿主单独处理。Gallery 示例不表示产品已接入。真实屏幕阅读器、系统窗口和产品视觉验收仍需单独完成。
