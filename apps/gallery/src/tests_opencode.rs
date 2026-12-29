use rune::rune_a11y::{Live, Role};
use rune::{Env, Runtime};
use rune_component_contracts::{EditMode, Locale, ProgressState};

use crate::gallery_view::gallery_view;
use crate::model::{Consumer, Fixture, Story, Variant};

#[test]
fn opencode_preview_is_responsive_and_interactive() {
    for locale in Locale::ALL {
        for dark in [false, true] {
            for width in [320., 900.] {
                let mut s = Fixture::new(
                    Consumer::Siftivra,
                    Variant::Wrapped,
                    dark,
                    EditMode::Editable,
                    ProgressState::Measured {
                        done: 50,
                        total: 100,
                    },
                );
                s.locale = locale;
                s.story = Story::OpenCode;
                s.preferences.larger_text = width == 320.;
                let mut rt = Runtime::new(s, gallery_view, (width, 650.), Env::new(dark, 1.));
                rt.frame(0.);
                let tree = rt.accessibility_tree();
                for role in [Role::Note, Role::ProgressIndicator, Role::Button] {
                    assert!(
                        tree.nodes.iter().any(|(_, n)| n.role() == role),
                        "{locale:?}/{dark}/{width}/{role:?}"
                    );
                }
                for (_, note) in tree.nodes.iter().filter(|(_, n)| n.role() == Role::Note) {
                    assert_eq!(note.live().unwrap_or(Live::Off), Live::Off);
                }
                for key in ["recent-notes", "recent-assets", "recent-report"] {
                    assert!(tree.nodes.iter().any(|(_, n)| n.author_id() == Some(key)
                        && n.role() == Role::Note
                        && n.label().is_some_and(|label| !label.is_empty())));
                }
                let (x, y) = rt.find("preview-cycle").expect("visible action");
                rt.pointer_down(x, y);
                rt.pointer_up(x, y);
                rt.frame(0.016);
                assert_eq!(
                    rt.state.progress,
                    ProgressState::Measured {
                        done: 100,
                        total: 100
                    }
                );
            }
        }
    }
}
