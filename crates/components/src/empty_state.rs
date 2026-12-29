//! Static copy for an empty list. The host decides when the list is empty.
use rune::{Align, El, col, text};
use rune_component_contracts::Locale;
use rune_kit_core::Kit;

/// A required identity or visible text field is blank.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum EmptyStateError {
    BlankKey,
    BlankTitle,
    BlankDescription,
}

impl core::fmt::Display for EmptyStateError {
    fn fmt(&self, f: &mut core::fmt::Formatter<'_>) -> core::fmt::Result {
        f.write_str(match self {
            Self::BlankKey => "empty state key is blank",
            Self::BlankTitle => "empty state title is blank",
            Self::BlankDescription => "empty state description is blank",
        })
    }
}

impl std::error::Error for EmptyStateError {}

/// Render a non-interactive empty list message with English language metadata.
/// Omit the description when the title is sufficient. The host owns all text.
pub fn empty_state(
    key: &str,
    title: &str,
    description: Option<&str>,
    kit: &Kit,
) -> Result<El, EmptyStateError> {
    empty_state_with_locale(key, title, description, Locale::En, kit)
}

/// Render one static note in the given language. Text is already localized.
/// The host handles loading, errors, access and any actions outside this note.
pub fn empty_state_with_locale(
    key: &str,
    title: &str,
    description: Option<&str>,
    locale: Locale,
    kit: &Kit,
) -> Result<El, EmptyStateError> {
    if key.trim().is_empty() {
        return Err(EmptyStateError::BlankKey);
    }
    if title.trim().is_empty() {
        return Err(EmptyStateError::BlankTitle);
    }
    if description.is_some_and(|value| value.trim().is_empty()) {
        return Err(EmptyStateError::BlankDescription);
    }

    let label = match description {
        Some(description) => format!("{title}\n{description}"),
        None => title.to_owned(),
    };
    let mut note = col()
        .key(key)
        .w_full()
        .min_w(0.0)
        .gap(4.0)
        .center()
        .role("note")
        .label(label)
        .lang(locale.tag())
        .child(
            text(title)
                .font(kit.ty.ui_medium)
                .color(kit.c.text_base)
                .align(Align::Center)
                .wrap_anywhere()
                .w_full()
                .a11y_hidden(),
        );
    if let Some(description) = description {
        note = note.child(
            text(description)
                .font(kit.ty.ui)
                .color(kit.c.text_muted)
                .align(Align::Center)
                .wrap_anywhere()
                .w_full()
                .a11y_hidden(),
        );
    }
    Ok(note)
}
