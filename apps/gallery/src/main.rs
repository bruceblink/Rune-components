mod benchmark;
mod component_view;
mod empty_state;
mod gallery_view;
mod model;
mod native_window;
mod notice;
#[cfg(feature = "opencode")]
mod opencode;
mod runtime;
mod scenarios;
mod status_badge;
mod theme;

#[cfg(test)]
mod tests_core;
#[cfg(test)]
mod tests_empty_state;
#[cfg(test)]
mod tests_notice;
#[cfg(all(test, feature = "opencode"))]
mod tests_opencode;
#[cfg(test)]
mod tests_progress;
#[cfg(test)]
mod tests_status_badge;

fn main() {
    match std::env::args().nth(1).as_deref() {
        Some("--native") => native_window::app(std::env::args().skip(2)).run(),
        Some("--bench") => benchmark::run(),
        _ => scenarios::suite(),
    }
}
