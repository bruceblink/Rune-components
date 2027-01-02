//! Compile as a test module in the isolated Siftivra G4.5 candidate only.
use crate::design_system::{ThemeTokens, typography};
use rune::Color;
use rune_component_contracts::{SemanticPalette, SemanticTheme, ThemeError, ThemeSpec, contrast};
use rune_components::theme_kit;

/// Rune stores linear RGB. Reject translucent and out-of-gamut tokens rather
/// than silently treating them as opaque sRGB bytes.
fn opaque_srgb(color: Color) -> Option<[u8; 3]> {
    if color.a != 1.0
        || ![color.r, color.g, color.b]
            .iter()
            .all(|v| (0.0..=1.0).contains(v))
    {
        return None;
    }
    Some([color.r, color.g, color.b].map(|v| {
        let encoded = if v <= 0.0031308 {
            12.92 * v
        } else {
            1.055 * v.powf(1.0 / 2.4) - 0.055
        };
        (encoded * 255.0).round() as u8
    }))
}

fn rgb(color: Color) -> [u8; 3] {
    opaque_srgb(color).expect("product role is opaque and in gamut")
}

fn semantic(tokens: ThemeTokens, outline: Color) -> SemanticTheme {
    SemanticTheme {
        base: ThemeSpec {
            dark: tokens.dark,
            canvas: rgb(tokens.canvas),
            accent: rgb(tokens.accent),
            button_height: typography::CONTROL_HEIGHT,
            control_radius: tokens.radius.control,
        },
        palette: SemanticPalette {
            surface: rgb(tokens.surface),
            text: rgb(tokens.text),
            muted: rgb(tokens.text_secondary),
            border: rgb(outline),
            focus: rgb(tokens.focus),
            on_accent: rgb(tokens.accent_text),
            success: rgb(tokens.success),
            warning: rgb(tokens.warning),
            danger: rgb(tokens.danger),
        },
        offline: rgb(tokens.offline),
        field_height: typography::COMPACT_CONTROL_HEIGHT,
        text_size: tokens.typography.body_size,
        focus_width: 1.0,
        // Unrelated to the search field; synthetic geometry for this probe.
        progress_height: 8.0,
    }
}

#[test]
fn encoding_round_trips_every_byte_and_rejects_nonopaque_colors() {
    for channel in 0..=255u8 {
        assert_eq!(
            opaque_srgb(Color::srgb_u8(channel, channel, channel)),
            Some([channel; 3])
        );
    }
    assert_eq!(opaque_srgb(Color::WHITE.alpha(0.5)), None);
    assert_eq!(
        opaque_srgb(Color {
            r: f32::NAN,
            ..Color::WHITE
        }),
        None
    );
    assert_eq!(
        opaque_srgb(Color {
            r: 1.01,
            ..Color::WHITE
        }),
        None
    );
}

#[test]
fn actual_roles_report_contract_results() {
    for dark in [false, true] {
        let t = ThemeTokens::for_appearance(dark);
        for (role, outline) in [
            ("separator", t.separator),
            ("control", t.control_border),
            ("necessary", t.necessary_control_border),
        ] {
            let s = semantic(t, outline);
            let p = s.palette;
            println!(
                "dark={dark} {role} outline={:?} canvas={:.3} surface={:.3} sidebar={:.3} result={:?}",
                p.border,
                contrast(p.border, s.base.canvas),
                contrast(p.border, p.surface),
                contrast(p.border, rgb(t.sidebar)),
                s.validate()
            );
            for (name, fg, bg) in [
                ("text/surface", p.text, p.surface),
                ("muted/surface", p.muted, p.surface),
                ("focus/surface", p.focus, p.surface),
                ("accent/surface", s.base.accent, p.surface),
                ("warning/surface", p.warning, p.surface),
                ("danger/surface", p.danger, p.surface),
                ("success/surface", p.success, p.surface),
                ("on-accent/accent", p.on_accent, s.base.accent),
            ] {
                println!("  {name} {:.3}", contrast(fg, bg));
            }
            assert_eq!(theme_kit(s).is_ok(), s.validate().is_ok());
            let expected = match (dark, role) {
                (_, "separator") | (true, "control") => Err(ThemeError::Contrast("border/surface")),
                (false, "control" | "necessary") => Err(ThemeError::Contrast("warning/surface")),
                (true, "necessary") => Ok(()),
                _ => unreachable!(),
            };
            assert_eq!(s.validate(), expected);
            if role == "necessary" {
                for adjacent in [s.base.canvas, p.surface, rgb(t.sidebar)] {
                    assert!(contrast(p.border, adjacent) >= 3.0);
                }
            }
            assert_eq!(contrast(p.warning, p.surface) >= 4.5, dark);
        }
    }
}

#[test]
fn warning_label() {
    for dark in [false, true] {
        let t = ThemeTokens::for_appearance(dark);
        let mut s = semantic(t, t.necessary_control_border);
        let original = s.palette.warning;
        let color = t.warning;
        let factor = if dark { 1.0 } else { 0.72 };
        s.palette.warning = rgb(Color {
            r: color.r * factor,
            g: color.g * factor,
            b: color.b * factor,
            a: color.a,
        });
        for bg in [s.palette.surface, s.base.canvas, rgb(t.sidebar)] {
            let c = contrast(s.palette.warning, bg);
            println!(
                "dark={dark} original={original:?} candidate={:?} bg={bg:?} ratio={c:.3}",
                s.palette.warning
            );
            assert!(c >= 4.5);
        }
        assert_eq!(rgb(t.warning), original);
        s.validate().unwrap();
        assert!(theme_kit(s).is_ok());
    }
}

#[test]
fn notice_warning_label_roles() {
    // The shared Notice uses a description, not a title. Test the optional
    // upstream title separately on its tinted background, not the canvas.
    for (dark, warning, title_passes) in [
        (false, [157, 94, 0], false),
        (false, [145, 86, 0], true),
        (true, [245, 183, 91], true),
    ] {
        let t = ThemeTokens::for_appearance(dark);
        let mut theme = semantic(t, t.necessary_control_border);
        theme.palette.warning = warning;
        let kit = theme_kit(theme).unwrap();
        let bg = rgb(kit.c.warning.bg);
        let body = contrast(rgb(kit.c.text_base), bg);
        let icon = contrast(rgb(kit.c.warning.icon), bg);
        let title = contrast(rgb(kit.c.warning.fg), bg);
        println!("{warning:?} bg={bg:?} body={body:.3} icon={icon:.3} title={title:.3}");
        assert!(body >= 4.5);
        assert!(icon >= 3.0);
        assert_eq!(title >= 4.5, title_passes);
    }
}

#[test]
fn warning_pixels() {
    type Sample = (bool, [u8; 3]);
    fn view(s: &Sample, _: &mut rune::Cx<Sample>) -> rune::El {
        use rune_components::{NoticeAnnouncement, NoticeState, NoticeTone, notice};
        let t = ThemeTokens::for_appearance(s.0);
        let mut theme = semantic(t, t.necessary_control_border);
        theme.palette.warning = s.1;
        let kit = theme_kit(theme).unwrap();
        notice(
            "warn",
            "Warning: waiting for connection",
            NoticeState::new(NoticeTone::Warning, NoticeAnnouncement::Static),
            &kit,
        )
        .unwrap()
    }
    for s in [
        (false, [157, 94, 0]),
        (false, [145, 86, 0]),
        (true, [245, 183, 91]),
    ] {
        let mut rt = rune::Runtime::new(s, view, (420., 80.), rune::Env::new(true, 2.));
        rt.frame(0.);
        let px = rt.capture_subtree_pixels("warn").unwrap();
        assert_eq!(px.size(), (840, 160));
        let (background, body) = if s.0 {
            ([41, 38, 33], [238, 238, 241])
        } else {
            ([233, 227, 223], [26, 28, 31])
        };
        // Allow font rasterization to vary; check opaque interiors, not edge coverage.
        for color in [background, s.1, body] {
            assert!(
                px.rgba()
                    .as_chunks::<4>()
                    .0
                    .iter()
                    .any(|c| c[3] == 255 && c[..3] == color),
                "missing opaque {color:?} in warning sample {s:?}"
            );
        }
        assert!(contrast(body, background) >= 4.5);
        assert!(contrast(s.1, background) >= 3.0);
    }
}
