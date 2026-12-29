use crate::model::{Fixture, local};
use rune::{El, col};
use rune_components::empty_state_with_locale;
use rune_kit_core::Kit;

pub(super) fn empty_gallery(s: &Fixture, kit: &Kit) -> El {
    let (short, title, description) = if s.empty_pap {
        (
            [
                "No example agents.",
                "没有示例代理。",
                "沒有範例代理。",
                "サンプルエージェントはありません。",
            ],
            [
                "No example tasks match.",
                "没有匹配的示例任务。",
                "沒有符合條件的範例任務。",
                "一致するサンプルタスクはありません。",
            ],
            [
                "Try another task filter.",
                "请尝试其他任务筛选条件。",
                "請嘗試其他任務篩選條件。",
                "別のタスクフィルターを試してください。",
            ],
        )
    } else {
        (
            [
                "No articles yet.",
                "暂无文章。",
                "目前沒有文章。",
                "記事はまだありません。",
            ],
            [
                "No articles match this search.",
                "没有匹配搜索的文章。",
                "沒有符合搜尋條件的文章。",
                "検索に一致する記事はありません。",
            ],
            [
                "Try another search or source.",
                "请尝试其他搜索词或来源。",
                "請嘗試其他搜尋字詞或來源。",
                "別の検索語または情報源を試してください。",
            ],
        )
    };
    col()
        .key("empty-state-gallery")
        .w_full()
        .min_w(0.0)
        .gap(24.0)
        .child(
            empty_state_with_locale("empty-short", local(s.locale, short), None, s.locale, kit)
                .expect("nonblank synthetic title"),
        )
        .child(
            empty_state_with_locale(
                "empty-described",
                local(s.locale, title),
                Some(local(s.locale, description)),
                s.locale,
                kit,
            )
            .expect("nonblank synthetic copy"),
        )
}
