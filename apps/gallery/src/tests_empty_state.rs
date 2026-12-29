use rune::rune_a11y::{Action, Live, Role};
use rune::{Env, Runtime};
use rune_component_contracts::{EditMode, Locale, ProgressState};
use rune_components::{EmptyStateError, empty_state, empty_state_with_locale};

use crate::gallery_view::gallery_view;
use crate::model::{Consumer, Fixture, Variant};

#[test]
fn empty_state_rejects_blank_fields() {
    let k = rune_components::kit(rune_component_contracts::sift_theme(true));
    for (key, title, description, error) in [
        (" \n", "No items", None, EmptyStateError::BlankKey),
        ("items", "\t", None, EmptyStateError::BlankTitle),
        (
            "items",
            "No items",
            Some(" \n"),
            EmptyStateError::BlankDescription,
        ),
    ] {
        assert!(matches!(empty_state(key, title, description, &k), Err(actual) if actual == error));
    }
    assert!(empty_state("items", "No items", None, &k).is_ok());
}

#[test]
fn empty_state_exposes_one_static_note_for_each_item() {
    for locale in Locale::ALL {
        for dark in [false, true] {
            for pap in [false, true] {
                let mut s = Fixture::new(
                    Consumer::Siftivra,
                    Variant::Wrapped,
                    dark,
                    EditMode::Editable,
                    ProgressState::Unknown,
                );
                s.locale = locale;
                s.story = crate::model::Story::EmptyState;
                s.empty_pap = pap;
                s.preferences.larger_text = true;
                s.preferences.increased_contrast = true;
                let mut rt = Runtime::new(s, gallery_view, (320., 650.), Env::new(dark, 1.));
                rt.frame(0.);
                let tree = rt.accessibility_tree();
                let notes: Vec<_> = tree
                    .nodes
                    .iter()
                    .filter(|(_, n)| n.role() == Role::Note)
                    .collect();
                assert_eq!(notes.len(), 2, "{locale:?}/{dark}/{pap}");
                for (_, node) in notes {
                    assert_eq!(node.live().unwrap_or(Live::Off), Live::Off);
                    assert_eq!(node.language(), Some(locale.tag()));
                    assert!(node.label().is_some_and(|label| !label.trim().is_empty()));
                    assert!(node.children().is_empty(), "text must not be read twice");
                    assert!(!node.supports_action(Action::Focus));
                    assert!(!node.supports_action(Action::Click));
                }
                let elements = rt.elements();
                for key in ["empty-short", "empty-described"] {
                    let r = elements
                        .iter()
                        .find(|e| e.key.as_deref() == Some(key))
                        .unwrap()
                        .rect;
                    assert!(
                        r[0] >= 0. && r[0] + r[2] <= 320.1 && r[3] > 0. && r[1] + r[3] <= 650.1,
                        "{key}: {r:?}"
                    );
                }
            }
        }
    }
}

#[test]
fn empty_state_preserves_host_text_and_locale() {
    fn view(_: &Fixture, _: &mut rune::Cx<Fixture>) -> rune::El {
        let k = rune_components::kit(rune_component_contracts::sift_theme(false));
        empty_state_with_locale(
            "items",
            "No items",
            Some("Try another search."),
            Locale::Ja,
            &k,
        )
        .unwrap()
    }
    let s = Fixture::new(
        Consumer::Siftivra,
        Variant::Wrapped,
        false,
        EditMode::Editable,
        ProgressState::Unknown,
    );
    let mut rt = Runtime::new(s, view, (320., 200.), Env::new(false, 1.));
    rt.frame(0.);
    let tree = rt.accessibility_tree();
    let note = &tree
        .nodes
        .iter()
        .find(|(_, n)| n.role() == Role::Note)
        .unwrap()
        .1;
    assert_eq!(note.label(), Some("No items\nTry another search."));
    assert_eq!(note.language(), Some("ja"));
    assert_eq!(note.live().unwrap_or(Live::Off), Live::Off);
}
