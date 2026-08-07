use super::*;

#[test]
fn macos_launcher_script_shows_alerts_and_uses_terminal_launcher() {
    let script = macos_launcher_script(
        MacTerminalKind::Ghostty,
        "/tmp/jcode",
        Path::new("/Users/test/Applications/Jcode.app"),
    );
    assert!(script.contains("display alert \"Jcode launch failed\""));
    assert!(script.contains("jcode setup-launcher"));
    assert!(script.contains("/usr/bin/open -na Ghostty"));
    assert!(script.contains("macos-launcher.log"));
}

/// The here-doc terminator must sit on its own line. The redirect appended
/// after the launch command (`>>"$LOG_FILE" 2>&1`) must not be glued to the
/// `APPLESCRIPT` terminator, or bash won't close the here-doc and will feed the
/// trailing script (including the `>`) to `osascript`, which then fails to
/// compile. See the grouped `{ ... }` launch block in `macos_launcher_script`.
#[test]
fn macos_launcher_script_terminates_heredoc_on_its_own_line() {
    for kind in [MacTerminalKind::AppleTerminal, MacTerminalKind::Ghostty] {
        let script = macos_launcher_script(
            kind,
            "/tmp/jcode",
            Path::new("/Users/test/Applications/Jcode.app"),
        );
        // No here-doc terminator may be followed on the same line by the log redirect.
        assert!(
            !script.contains("APPLESCRIPT >>"),
            "log redirect glued to here-doc terminator for {kind:?}"
        );
        // The launch block must be a grouped command so the terminator stays clean.
        assert!(script.contains("\n{\n"), "expected grouped launch block for {kind:?}");
        assert!(script.contains("\n} >>\"$LOG_FILE\" 2>&1\n"));
    }
}

#[test]
fn macos_launcher_icon_asset_is_valid_icns_container() {
    assert!(MACOS_APP_ICON_BYTES.starts_with(b"icns"));
    assert!(MACOS_APP_ICON_BYTES.len() > 1024);
}

#[test]
fn macos_launcher_refreshes_when_new_bundle_missing() {
    let temp = tempfile::tempdir().expect("tempdir");
    let app_dir = temp.path().join("Jcode.app");
    let legacy_app_dir = temp.path().join("jcode.app");
    let state = SetupHintsState {
        desktop_shortcut_created: true,
        ..SetupHintsState::default()
    };

    assert!(should_refresh_macos_app_launcher_paths(
        &state,
        &app_dir,
        &legacy_app_dir,
    ));
}

#[test]
fn macos_launcher_refreshes_when_legacy_bundle_exists() {
    let temp = tempfile::tempdir().expect("tempdir");
    let app_dir = temp.path().join("Jcode.app");
    let legacy_app_dir = temp.path().join("jcode.app");
    std::fs::create_dir_all(&app_dir).expect("create new app dir");
    std::fs::create_dir_all(&legacy_app_dir).expect("create legacy app dir");
    let state = SetupHintsState {
        desktop_shortcut_created: true,
        ..SetupHintsState::default()
    };

    assert!(should_refresh_macos_app_launcher_paths(
        &state,
        &app_dir,
        &legacy_app_dir,
    ));
}

#[test]
fn macos_launcher_refreshes_when_new_bundle_is_plain_file() {
    let temp = tempfile::tempdir().expect("tempdir");
    let app_dir = temp.path().join("Jcode.app");
    let legacy_app_dir = temp.path().join("jcode.app");
    std::fs::write(&app_dir, "broken").expect("write broken launcher file");
    let state = SetupHintsState {
        desktop_shortcut_created: true,
        ..SetupHintsState::default()
    };

    assert!(should_refresh_macos_app_launcher_paths(
        &state,
        &app_dir,
        &legacy_app_dir,
    ));
}

#[test]
fn macos_launcher_refreshes_when_bundle_is_incomplete() {
    let temp = tempfile::tempdir().expect("tempdir");
    let app_dir = temp.path().join("Jcode.app");
    let legacy_app_dir = temp.path().join("jcode.app");
    std::fs::create_dir_all(app_dir.join("Contents")).expect("create incomplete bundle");
    std::fs::write(macos_app_launcher_info_plist_path(&app_dir), "plist").expect("write plist");
    let state = SetupHintsState {
        desktop_shortcut_created: true,
        ..SetupHintsState::default()
    };

    assert!(!macos_app_launcher_is_valid(&app_dir));
    assert!(should_refresh_macos_app_launcher_paths(
        &state,
        &app_dir,
        &legacy_app_dir,
    ));
}

#[test]
fn macos_launcher_does_not_refresh_when_new_bundle_exists() {
    let temp = tempfile::tempdir().expect("tempdir");
    let app_dir = temp.path().join("Jcode.app");
    let legacy_app_dir = temp.path().join("jcode.app");
    std::fs::create_dir_all(app_dir.join("Contents").join("MacOS")).expect("create new app dir");
    std::fs::create_dir_all(app_dir.join("Contents").join("Resources"))
        .expect("create resources dir");
    std::fs::write(macos_app_launcher_info_plist_path(&app_dir), "plist").expect("write plist");
    std::fs::write(macos_app_launcher_executable_path(&app_dir), "#!/bin/sh\n")
        .expect("write launcher executable");
    std::fs::write(macos_app_launcher_icon_path(&app_dir), MACOS_APP_ICON_BYTES)
        .expect("write launcher icon");
    let state = SetupHintsState {
        desktop_shortcut_created: true,
        ..SetupHintsState::default()
    };

    assert!(macos_app_launcher_is_valid(&app_dir));
    assert!(!should_refresh_macos_app_launcher_paths(
        &state,
        &app_dir,
        &legacy_app_dir,
    ));
}

#[test]
fn macos_launcher_refreshes_when_icon_missing() {
    let temp = tempfile::tempdir().expect("tempdir");
    let app_dir = temp.path().join("Jcode.app");
    let legacy_app_dir = temp.path().join("jcode.app");
    std::fs::create_dir_all(app_dir.join("Contents").join("MacOS")).expect("create new app dir");
    std::fs::write(macos_app_launcher_info_plist_path(&app_dir), "plist").expect("write plist");
    std::fs::write(macos_app_launcher_executable_path(&app_dir), "#!/bin/sh\n")
        .expect("write launcher executable");
    let state = SetupHintsState {
        desktop_shortcut_created: true,
        ..SetupHintsState::default()
    };

    assert!(!macos_app_launcher_is_valid(&app_dir));
    assert!(should_refresh_macos_app_launcher_paths(
        &state,
        &app_dir,
        &legacy_app_dir,
    ));
}

#[test]
fn desktop2_bundle_is_valid_when_all_siblings_present() {
    let temp = tempfile::tempdir().expect("tempdir");
    let app_dir = temp.path().join("Jcode.app");
    let macos_dir = app_dir.join("Contents").join("MacOS");
    std::fs::create_dir_all(&macos_dir).expect("create MacOS dir");
    std::fs::create_dir_all(app_dir.join("Contents").join("Resources"))
        .expect("create resources dir");
    std::fs::write(macos_app_launcher_info_plist_path(&app_dir), "plist").expect("write plist");
    for name in ["jcode-desktop2", "jcode", "jcode-harness-api-bridge"] {
        std::fs::write(macos_dir.join(name), "binary").expect("write sibling");
    }
    std::fs::write(macos_app_launcher_icon_path(&app_dir), MACOS_APP_ICON_BYTES)
        .expect("write launcher icon");

    assert!(macos_app_launcher_is_valid(&app_dir));
}

#[test]
fn desktop2_bundle_is_invalid_when_sibling_missing() {
    let temp = tempfile::tempdir().expect("tempdir");
    let app_dir = temp.path().join("Jcode.app");
    let macos_dir = app_dir.join("Contents").join("MacOS");
    std::fs::create_dir_all(&macos_dir).expect("create MacOS dir");
    std::fs::create_dir_all(app_dir.join("Contents").join("Resources"))
        .expect("create resources dir");
    std::fs::write(macos_app_launcher_info_plist_path(&app_dir), "plist").expect("write plist");
    // Only the desktop2 app is present; the runtime siblings are missing.
    std::fs::write(macos_dir.join("jcode-desktop2"), "binary").expect("write app");
    std::fs::write(macos_app_launcher_icon_path(&app_dir), MACOS_APP_ICON_BYTES)
        .expect("write launcher icon");

    assert!(!macos_app_launcher_is_valid(&app_dir));
}

#[test]
fn launcher_kind_executable_names_are_correct() {
    assert_eq!(LauncherKind::Desktop.executable(), "jcode-desktop2");
    assert_eq!(
        LauncherKind::Terminal(MacTerminalKind::Ghostty).executable(),
        "jcode-launcher"
    );
}
