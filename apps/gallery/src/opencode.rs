//! Optional OpenCode theme preview using the public component APIs.
use rune::{Cx, El, ScrollSpec, TextStyle, col, icon, row, text};
use rune_component_contracts::ThemeEnvironment;
use rune_components::{
    ButtonState, Intent, NoticeTone, button_with_intent, empty_state_with_locale,
    progress_with_locale, status_badge_with_locale,
};
use rune_kit_core::{Divider, Kit};

use crate::gallery_view::cycle_progress;
use crate::model::{Fixture, local};

pub(super) fn view(s: &Fixture, cx: &mut Cx<Fixture>) -> El {
    let env = ThemeEnvironment {
        text_scale: cx.system_text_scale(),
        increased_contrast: cx.system_increased_contrast(),
        reduced_motion: cx.system_reduced_motion(),
        touch_controls: cx.touch_controls(),
    };
    let preferences = s.preferences.resolve(env);
    cx.reduced_motion(preferences.reduced_motion);
    let mut kit = rune_theme_opencode::kit(s.dark).with_text_scale(preferences.text_scale);
    if preferences.increased_contrast {
        kit = kit.increased_contrast();
    }
    if preferences.touch_controls {
        kit = kit.with_touch_controls(true);
    }
    kit.c.text_muted = rune_kit_core::legible_on_all(kit.c.text_muted, &[kit.c.page], 4.5);
    kit.c.text_weak = kit.c.text_muted;
    let spacing = preferences.density.spacing();
    col()
        .h_full()
        .w_full()
        .scroll(ScrollSpec::default())
        .fill(kit.c.page)
        .padding(spacing.relaxed)
        .lang(s.locale.tag())
        .child(
            col()
                .key("opencode-preview")
                .w_full()
                .max_w(760.)
                .min_w(0.)
                .self_center()
                .gap(spacing.relaxed)
                .child(header(s, &kit, preferences.text_scale))
                .child(Divider::horizontal().build(&kit))
                .child(progress_section(s, &kit))
                .child(Divider::horizontal().build(&kit))
                .child(recent_section(s, &kit))
                .child(Divider::horizontal().build(&kit))
                .child(empty_section(s, &kit)),
        )
}

fn recent_section(s: &Fixture, kit: &Kit) -> El {
    let heading = local(
        s.locale,
        ["Recent transfers", "最近传输", "最近傳輸", "最近の転送"],
    );
    let entries = [
        (
            "recent-notes",
            [
                "Project notes",
                "项目笔记",
                "專案筆記",
                "プロジェクトノート",
            ],
            ["Verified", "已校验", "已驗證", "検証済み"],
            NoticeTone::Success,
        ),
        (
            "recent-assets",
            ["Design assets", "设计素材", "設計素材", "デザイン素材"],
            ["Retry pending", "待重试", "待重試", "再試行待ち"],
            NoticeTone::Warning,
        ),
        (
            "recent-report",
            ["Report", "报告", "報告", "レポート"],
            ["Cancelled", "已取消", "已取消", "キャンセル済み"],
            NoticeTone::Offline,
        ),
    ];
    col()
        .key("preview-recent-section")
        .w_full()
        .min_w(0.)
        .gap(6.)
        .child(
            text(heading)
                .font(kit.ty.ui_medium)
                .color(kit.c.text_base)
                .wrap_anywhere(),
        )
        .children(entries.map(|(key, name, status, tone)| {
            row()
                .w_full()
                .min_w(0.)
                .gap(8.)
                .py(4.)
                .center_y()
                .justify_between()
                .flex_wrap()
                .child(
                    row()
                        .min_w(0.)
                        .gap(8.)
                        .center_y()
                        .child(
                            icon(&rune_theme_opencode::icons::FILE_DOCUMENT, 16.)
                                .color(kit.c.icon_muted)
                                .a11y_hidden(),
                        )
                        .child(
                            text(local(s.locale, name))
                                .font(kit.ty.ui)
                                .color(kit.c.text_base)
                                .wrap_anywhere()
                                .shrink(),
                        ),
                )
                .child(
                    status_badge_with_locale(key, local(s.locale, status), tone, s.locale, kit)
                        .expect("nonblank preview status"),
                )
        }))
}

fn header(s: &Fixture, kit: &Kit, scale: f32) -> El {
    let title = local(
        s.locale,
        ["Transfer overview", "传输概览", "傳輸概覽", "転送の概要"],
    );
    let ready = local(s.locale, ["Ready", "就绪", "就緒", "準備完了"]);
    let heading = TextStyle {
        size: 24. * scale,
        line_height: 32. * scale,
        ..kit.ty.body_medium
    };
    col().w_full().min_w(0.).gap(8.).child(
        row()
            .w_full()
            .min_w(0.)
            .gap(8.)
            .center_y()
            .flex_wrap()
            .child(
                icon(&rune_theme_opencode::icons::FOLDER, 20.)
                    .color(kit.c.icon_muted)
                    .a11y_hidden(),
            )
            .child(
                text(title)
                    .font(heading)
                    .color(kit.c.text_base)
                    .wrap_anywhere(),
            )
            .child(
                status_badge_with_locale(
                    "preview-ready",
                    ready,
                    NoticeTone::Success,
                    s.locale,
                    kit,
                )
                .expect("nonblank preview status"),
            ),
    )
}

fn progress_section(s: &Fixture, kit: &Kit) -> El {
    let title = local(
        s.locale,
        ["Transfer progress", "传输进度", "傳輸進度", "転送の進捗"],
    );
    let cycle = local(
        s.locale,
        [
            "Cycle sample progress",
            "切换示例进度",
            "切換範例進度",
            "サンプル進捗を切り替え",
        ],
    );
    col()
        .key("preview-progress-section")
        .w_full()
        .min_w(0.)
        .gap(8.)
        .child(
            progress_with_locale("preview-progress", title, s.progress, s.locale, kit)
                .expect("valid sample progress"),
        )
        .child(
            button_with_intent(
                "preview-cycle",
                cycle,
                Intent::Secondary,
                ButtonState::new(true),
                kit,
                cycle_progress,
            )
            .self_start(),
        )
}

fn empty_section(s: &Fixture, kit: &Kit) -> El {
    let heading = local(
        s.locale,
        ["Waiting queue", "等待队列", "等候佇列", "待機キュー"],
    );
    let title = local(
        s.locale,
        [
            "No transfers waiting",
            "没有排队中的传输",
            "沒有排隊中的傳輸",
            "待機中の転送はありません",
        ],
    );
    let description = local(
        s.locale,
        [
            "New transfers will wait here.",
            "新增的传输会在此等候。",
            "新增的傳輸會在此等候。",
            "新しい転送はここで待機します。",
        ],
    );
    col()
        .key("preview-items-section")
        .w_full()
        .min_w(0.)
        .gap(8.)
        .child(
            text(heading)
                .font(kit.ty.ui_medium)
                .color(kit.c.text_base)
                .wrap_anywhere(),
        )
        .child(
            empty_state_with_locale("preview-empty", title, Some(description), s.locale, kit)
                .expect("nonblank preview copy"),
        )
}
