# G4.6 Siftivra 控件主题隔离验证

日期：2027-01-02。继承 [G4.5 固定候选](g45-fixed-triad.md)。不修改三个产品仓库、主题或共享组件 API。

## 输入与实验范围

在 G4.5 的 Siftivra 隔离副本（源码 `00e10879dffdd18a512bcca1d285f04fca74e41f`、Rune A、组件 `b54c0303bf37f9b1d6757f75b2dfefc94a04cb5e`）增加一个测试模块。核查本机 Siftivra 当前主线 `7bce44e7fab84612b6a7395d25831551a48631de` 的两个主题源文件相对上述快照没有差异。本轮没有对新主线其他代码进行回归。

使用产品自身的 ThemeTokens 和组件库自身的 SemanticTheme 验证器，比较三类真实边框角色。Rune Color 存储线性 RGB；SemanticTheme 需要不透明的 8 位 sRGB。探针先执行 sRGB 编码和舍入，不把浮点线性值直接乘 255。拒绝透明、非有限和超范围分量。颜色比较不是实际像素对比度。主题使用产品现有控制高度、半径和搜索输入实际正文字号，焦点宽度取搜索外框的 1pt，进度高度为非搜索用途的合成值。

## 实际测量

三种边框分别映射到同一个 SemanticPalette.border，其他颜色均取实际产品角色。

- 浅色 separator：RGB 216,219,224，表面、画布和侧栏均 1.295:1，严格验证拒绝边框。
- 浅色 control_border 与 necessary_control_border 相同：RGB 130,137,147，三个相邻表面均 3.293:1，边框通过，但 warning/surface 为 3.753:1，严格验证拒绝警告色。
- 深色 separator 与 control_border 相同：RGB 48,50,57，表面 1.244:1，画布 1.402:1，侧栏 1.318:1，严格验证拒绝边框。
- 深色 necessary_control_border：RGB 111,113,120，表面 3.266:1，画布 3.682:1，侧栏 3.460:1。严格主题校验和主题 Kit 构造均通过。

浅色/深色的 text/surface 分别为 15.930:1 与 13.744:1；muted/surface 为 5.620:1 与 7.772:1；focus/surface 为 5.174:1 与 7.123:1；warning/surface 为 3.753:1 与 8.948:1。测量全部使用共享 contrast 函数。测试还记录 accent、danger、success 和 on-accent 的对比度。

## 复验

在 G4.5 已固定和生成锁的临时副本中执行。不得在产品真实工作树追加测试文件。以下命令的 COMPONENTS、CANDIDATE 路径分别指本仓库和隔离的 Siftivra apps/desktop。

```sh
cp "$COMPONENTS/integration/g46/theme_probe.rs" "$CANDIDATE/src/g46_theme.rs"
printf '\n#[cfg(test)]\nmod g46_theme;\n' >> "$CANDIDATE/src/main.rs"
cd "$CANDIDATE"
cargo test --offline --locked g46_theme -- --nocapture
cargo test --offline --locked
```

两项新增测试分别覆盖 256 个 sRGB 灰阶编码的精确回转（反例含透明、NaN、超范围），以及双主题六种边框映射、严格校验的准确错误原因、实际 Kit 构造及必要边框对三个相邻表面的对比度。macOS ARM64，Rust 1.101.0，后台执行。全量隔离候选回归 665 项通过、0 项失败、1 项忽略（外部合成样本测试），包含上述两项新增测试；保留 G4.5 原本的 663 项通过结果。

## 决策

保留原 Siftivra 主题；不要强行用一个共享 border 代替所有产品分隔线。必要边框可作为严格主题的候选输入，但浅色 warning 仍不满足共享主题作为文字颜色的 4.5:1 要求。该问题必须由产品明确警告文字与装饰色语义后修正，不放宽共享验证器。深色的完整主题构造通过不代表搜索界面接入成功：该界面仍以原始 control_border 为父容器边框，且有宿主负责的输入变化回调。下一切片优先比较现有搜索输入与共享 TextInput 的文字编辑、焦点、输入回调和布局，保留原始实现作为对照；原生输入法和视觉验收分别记录。不得据此切换任何产品依赖。

## G4.14 警告文字的单变量对照

沿用上面的固定副本和命令，新增 `warning_label`。原始浅色警告文字为 RGB 182,110,0，实测 3.753:1，未通过 4.5:1。只在隔离探针中将浅色警告文字的线性 RGB 分量乘以 0.72，再编码为 RGB 157,94,0。三处背景（表面、画布、侧栏）在此浅色主题相同，对比度均为 4.856:1。深色保持原值，依次为 8.948:1、10.089:1 和 9.480:1。两种主题均使用必要控件边框，严格验证和 Kit 构造通过。

这是固定主题的候选字色，不是通用变换。保留原有失败对照，不改产品装饰色、组件默认值或依赖。三项主题探针、隔离编译和严格 Clippy 通过。未验收真实像素、焦点或产品接入。

## G4.15 提示框背景对照

沿用 G4.14 来源与运行方式，第四项探针核对 Kit 构造后的实际色值。固定 Rune 的 [Callout](https://github.com/anomalyco/rune/blob/080b6271e3f0d3e15b2d7c0a718265217a6a8084/crates/rune-kit-core/src/containers/callout.rs#L262-L303) 在警告背景上分别使用正文、图标和标题色。[Notice](../crates/components/src/notice.rs) 只设置说明文字，不设置标题。

浅色背景 RGB 233,227,223。G4.14 候选在此背景上的图标为 4.094:1，高于 3:1；正文为 13.431:1。若以后用于上游标题，4.094:1 不足 4.5:1。改用 RGB 145,86,0 作为第二个隔离候选时，标题达到 4.673:1。深色背景 RGB 41,38,33，正文 13.014:1，图标和可选标题 8.473:1。没有发现当前说明文字不达标，不能用普通表面测量替代带底色提示框检查。本轮未修改产品或默认主题，未测真实像素。

## G4.16 警告提示框离屏像素

在 Siftivra 543898a168526484303e5890ec8ee752f6d61126 的隔离副本中，沿用 G4.15 的三组颜色。
使用 Rune 080b6271e3f0d3e15b2d7c0a718265217a6a8084 和 Rune Components b54c0303bf37f9b1d6757f75b2dfefc94a04cb5e。
将本仓库的 [主题探针](../integration/g46/theme_probe.rs) 作为桌面测试模块，执行
`cargo test --offline --locked g46_theme`。第五项测试对 420 × 80 的 Notice 做两倍 CPU 离屏渲染，
核对 840 × 160 的捕获尺寸，并检查背景、警告色和正文色均有不透明像素。正文相对背景至少 4.5:1，图标至少 3:1。

macOS ARM64 浅色两组均检出背景 RGB 233,227,223、正文 RGB 26,28,31；深色检出背景 RGB 41,38,33、
正文 RGB 238,238,241。三组各有 3936 个不透明警告色像素。计数仅供复核，不固定字体抗锯齿结果。
该检查不判定像素位置、文字完整性、标题、焦点或原生 GPU 效果。未修改消费者仓库或生产配色。
