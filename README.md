# Rune Components
A Rust component library built on Rune and Rune Kit Core, with explicit state contracts, semantic themes, and a runnable Gallery. Consumer targets: Siftivra, RoamSend, and Personal Agent Platform (PAP).

**Development status:** Components include Button, TextInput, Progress, Notice, StatusBadge and EmptyState. Native/device acceptance is ongoing; not production-ready.

The `v0.1.0-rc.1` tag identifies the earlier development source prerelease at `df45f40`. Subsequent development source includes EmptyState and the optional OpenCode Gallery preview. The tag and consumer pins remain unchanged.

## Build and run
Use Rust 1.101.0 for this repository's full development CI (`rust-toolchain.toml`). Rust Edition 2024 remains unchanged. The Cargo `rust-version` stays at 1.99.1, verified by an independent Linux minimum supported Rust version (MSRV) gate. This toolchain pin applies only to this repository. Cargo fetches Rune at the exact Git revision in Cargo.toml and Cargo.lock. No sibling Rune checkout is required.
```sh
cargo test --locked --workspace --features rune-components-gallery/visual
cargo clippy --locked --workspace --all-targets --features rune-components-gallery/visual --no-deps -- -D warnings
python scripts/verify_baseline.py
cargo run --locked -p rune-components-gallery --features visual -- --native
```
The independent MSRV gate uses Rust 1.99.1, checks frozen dependencies, runs contract tests, and type-checks the components and Gallery feature combinations. It does not replace full three-platform development checks or native-device acceptance. See [acceptance standard](docs/acceptance-standard.md) for the precise commands.

Headless screenshot reference (Python 3.11+, Pillow):
```sh
cargo build --locked -p rune-components-gallery --features visual
python scripts/run_localized_visual.py target/debug/rune-components-gallery
python scripts/check_localized_visual.py
```
Windows: append .exe to binary path. Native GUI needs a desktop/compositor; see docs/native-platform.md. CPU snapshots are not native window acceptance.

## Layout
- crates/contracts: pure Rust state and semantic theme contracts.
- crates/components: public wrappers and theme adapter. Stable facade for initial components; no UI renderer fork.
- apps/gallery: isolated development and test app.
- integration/: read-only product-source probes; optional and not part of the default workspace.
- scripts/: lock checks, visual evidence, native diagnostics.
- docs/: design and development plan, architecture, release and acceptance evidence.

See examples/README.md, benchmarks/README.md, CONTRIBUTING.md and docs/compatibility-policy.md. Source is GPL-3.0-or-later; Rune is an external MIT dependency (NOTICE). No formal production release or consumer migration. Development source pre-releases follow [release policy](docs/release-policy.md).

唯一的产品设计与开发排期入口：[设计与开发计划](docs/01-design-development-plan.md)。

## Compact status badge (G4.3)

Use `status_badge` or `status_badge_with_locale` for a static compact label; domain status and localized text remain host-owned. Use Notice when an announcement is required. For the synthetic three-consumer story, run the Gallery with `GALLERY_STORY=status-badge`; see [G4.3 extraction and compatibility](docs/g43-triad-status-badge.md). No consumer pins or production integrations are changed.

## Empty lists (G4.4)

Use `empty_state` or `empty_state_with_locale` for a static title and optional description. The host decides when the list is empty. See [G4.4](docs/g44-empty-state.md).

## Optional OpenCode Gallery preview

The `opencode` feature enables the pinned upstream `rune-theme-opencode` for the Gallery. Other stories and the component library retain their default themes. The preview uses synthetic transfer examples and a working sample-progress control.

```sh
GALLERY_STORY=opencode GALLERY_LOCALE=zh-Hans GALLERY_THEME=dark cargo run --locked -p rune-components-gallery --features visual,opencode -- --native
cargo build --locked -p rune-components-gallery --features visual,opencode
python scripts/run_opencode_visual.py target/debug/rune-components-gallery
```

The CPU script requires Pillow and writes images and trees under `evidence/opencode-visual/`. On Windows, append `.exe` to the binary path. The native command opens a window.

The theme and icons come from [OpenCode UI tokens and icons in the pinned Rune source](https://github.com/anomalyco/rune/tree/080b6271e3f0d3e15b2d7c0a718265217a6a8084/themes/opencode). The optional story loads Inter and IBM Plex Mono from that dependency. Their upstream [Inter license](https://github.com/anomalyco/rune/blob/080b6271e3f0d3e15b2d7c0a718265217a6a8084/themes/opencode/assets/fonts/Inter-LICENSE.txt) and [IBM Plex Mono license](https://github.com/anomalyco/rune/blob/080b6271e3f0d3e15b2d7c0a718265217a6a8084/themes/opencode/assets/fonts/IBMPlexMono-LICENSE.txt) use the SIL Open Font License 1.1. See [NOTICE](NOTICE) and the upstream [third-party notices](https://github.com/anomalyco/rune/blob/080b6271e3f0d3e15b2d7c0a718265217a6a8084/THIRD_PARTY_NOTICES.md).

## Semantic theme profiles (G3.2)
Existing `theme_kit(theme)` preserves the initial reference styling. Use `themed_kit(theme, preferences, environment)` for deterministic profiles or `view_theme_kit(theme, preferences, cx)` once at the application root to follow system accessibility preferences. See [G3.2 design](docs/g32-theme-gallery.md).

The interactive Gallery supports density, text size, increased contrast, reduced motion and language switching. To run the additional CPU theme matrix after building the Gallery:
```sh
python scripts/run_theme_visual.py target/debug/rune-components-gallery
```

## Persistent feedback (G4.1)
Use `notice` or `notice_with_locale` with a host-provided nonblank message and explicit `NoticeState`. Visual tone does not choose an announcement policy. See [G4.1 design](docs/g41-status-notice.md). Run the opt-in CPU matrix with `python scripts/run_notice_visual.py target/debug/rune-components-gallery`.
