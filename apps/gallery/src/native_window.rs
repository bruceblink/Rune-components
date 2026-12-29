use crate::gallery_view::gallery_view;
use crate::model::Fixture;
use crate::runtime::native_poll;
use crate::scenarios::init;

pub(super) fn app(args: impl IntoIterator<Item = String>) -> rune::App<Fixture> {
    let state = init();
    let mut spec = rune::AppSpec::new("Rune Components Gallery", (420., 650.), init, gallery_view);
    #[cfg(feature = "opencode")]
    if state.story == crate::model::Story::OpenCode {
        spec.fonts = rune_theme_opencode::FONTS;
        spec.families = rune_theme_opencode::FAMILIES;
    }
    spec.min_size = Some((320., 300.));
    spec.poll = Some(native_poll);
    rune::App::new(spec)
        .with_state(state)
        .chrome(rune::Chrome {
            full_size_content: false,
            ..rune::Chrome::DEFAULT
        })
        .args(args)
}

#[cfg(test)]
#[test]
fn uses_the_system_titlebar() {
    assert!(!app(Vec::<String>::new()).chrome.full_size_content);
}
