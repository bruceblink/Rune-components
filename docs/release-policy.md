# 发布策略

当前开发候选组件版本为 `0.1.0-rc.1`。正式版本 `0.1.0` 尚未发布。项目许可证为 GPL-3.0-or-later。保留 Rune MIT 许可说明和所有第三方许可证。已公开发布的版本不得用于不同内容。

本库完整开发 CI 固定 Rust `1.101.0`，独立 Linux MSRV 门禁固定 `1.99.1`，Cargo `rust-version` 与 Edition 2024 不变。发布记录应保存开发工具链、最低版本、适用平台和实际验收结果；历史预发行记录保持不变。发布前补充最低版本下的完整适用测试与目标平台检查。

## 开发源码预发行

经所有者明确授权，可以发行固定开发候选。首次候选为 `v0.1.0-rc.1`，两个组件 crate 与 Gallery 的实际 Cargo 版本均为 `0.1.0-rc.1`。本渠道仅供隔离开发试验、源码阅读与复现，不是正式发布，不授权消费产品更新，不代表任何真实产品或原生设备验收。

`v0.1.0-rc.1` 已在 `df45f402049d00b9c6baaa0b568e03cffdf6d947` 预发行。后续 main 提交不属于该发行物，冻结候选的版本和锁保持不变。

1. 候选必须在现行主线正常合并，固定完整提交、Git tree、Rune 源码、Cargo.lock 摘要、Rust 工具链及许可证。旧开发候选锁不改写。
2. 核验合并后准确主线提交的 GitHub Actions push CI：Linux、macOS、Windows 的完整质量检查和独立 Linux MSRV 检查均成功。核验实际运行和 job ID；不得使用旧提交、部分通过、取消或跳过结果。
3. 从该提交的干净检出生成源码归档及清单。归档只含 Git 跟踪源码及许可证，不含构建环境、凭据或本地用户数据。归档、清单和 SHA-256 校验摘要共同交付。
4. GitHub 标签 `v0.1.0-rc.1` 必须指向该提交；Release 必须标记为 pre-release。实际回读标签、Release、附件及摘要。不可覆盖标签、复用已发行版本或发布到 crates.io。
5. 清单和说明明确标记 `production_eligible=false`。`compatibility-policy.json` 中正式发布状态保持 `unreleased`，正式发布提交保持空值，`production_integration=false`，不通过真实产品生产锁检查。正式版门槛见下节。
6. 获取预发行源码时以清单记录的完整 Git commit 和 Cargo 版本为准。消费产品保持当前 pin，直至各自独立获批并通过验收；从预发行回退到原固定提交即可。

### 预发行产物生成

在已核验的准确主线提交上，读取真实 GitHub Actions REST JSON（不手工构造或编辑）。在源码目录外保存运行凭证和候选产物。以下命令只生成清单及源码归档，不执行发行：

```sh
gh api repos/bruceblink/rune-components/actions/runs/<run-id> > /tmp/rune-run.json
gh api repos/bruceblink/rune-components/actions/runs/<run-id>/jobs > /tmp/rune-jobs.json
python scripts/prepare_prerelease.py --commit <full-main-sha> --run-json /tmp/rune-run.json --jobs-json /tmp/rune-jobs.json --output /tmp/rune-rc-artifact
(cd /tmp/rune-rc-artifact && sha256sum -c SHA256SUMS)
```

命令通过之后，发行操作仍必须由授权维护者使用明确的 pre-release 标记和准确源码目标执行，并回读验证。清单的 CI 记录仅证明所核验的托管质量结果。

## 正式发布冻结

发布前应在正式发布策略记录中固定并获批完整 40 位 Git 提交、组件版本、Rune revision、锁文件和构建产物摘要、Rust 工具链、兼容策略和平台范围。`compatibility-policy.json` 的 `development` 状态、`unreleased` 版本和 `publish=false` 开发配置不能作为正式发布策略。发布记录说明 API 变化、产品迁移、已知限制和回滚步骤。

## 正式发布验收顺序

1. 检查不可变依赖来源、格式、lint、状态测试、CPU 视觉和原生设备证据。
2. 完成三个真实产品的集成，并用同一正式发布策略检查 Siftivra、RoamSend、PAP 三个真实产品锁文件。
3. 检查许可证、产品素材来源和依赖来源。
4. 生成不可变发布清单和校验摘要，由三个产品分别进行审查更新，并记录三方可执行的回滚步骤。

源码发布不要求发布到 crates.io。创建 release 标签、发布 registry 包或发布二进制仍须获得明确授权。

当前真实产品集成、原生设备验收和生产锁检查状态见 [设计与开发计划](01-design-development-plan.md) 与 [兼容策略](compatibility-policy.md)。
