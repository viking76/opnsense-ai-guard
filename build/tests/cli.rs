use std::{
    fs,
    path::PathBuf,
    process::Command,
    time::{SystemTime, UNIX_EPOCH},
};

fn binary() -> &'static str {
    env!("CARGO_BIN_EXE_oag-build")
}

fn package_dir() -> PathBuf {
    PathBuf::from(env!("CARGO_MANIFEST_DIR"))
}

fn temp_manifest(content: &str) -> PathBuf {
    let unique = SystemTime::now()
        .duration_since(UNIX_EPOCH)
        .expect("system time")
        .as_nanos();
    let directory =
        std::env::temp_dir().join(format!("oag-build-test-{}-{}", std::process::id(), unique));
    fs::create_dir_all(&directory).expect("create temp directory");
    let path = directory.join("manifest.env");
    fs::write(&path, content).expect("write temp manifest");
    path
}

#[test]
fn verify_accepts_valid_manifest() {
    let output = Command::new(binary())
        .current_dir(package_dir())
        .args(["verify", "--manifest", "manifest.env"])
        .output()
        .expect("run verify");
    assert!(
        output.status.success(),
        "{}",
        String::from_utf8_lossy(&output.stderr)
    );
    assert!(String::from_utf8_lossy(&output.stdout).contains("manifest OK"));
}

#[test]
fn verify_rejects_invalid_manifest() {
    let path = temp_manifest("opnsense_version = 26.7.11\n");
    let output = Command::new(binary())
        .args(["verify", "--manifest"])
        .arg(&path)
        .output()
        .expect("run verify");
    assert!(!output.status.success());
}

#[test]
fn build_dry_run_prints_opnsense_commands() {
    let output = Command::new(binary())
        .current_dir(package_dir())
        .args(["build", "--dry-run", "--manifest", "manifest.env"])
        .output()
        .expect("run build dry-run");
    assert!(output.status.success());
    let stdout = String::from_utf8_lossy(&output.stdout);
    assert!(stdout.contains("package-ai-guard.sh"));
    assert!(stdout.contains("opnsense-update.sh"));
    assert!(stdout.contains("opnsense-dvd.sh"));
}

#[test]
fn clean_dry_run_does_not_remove_files() {
    let output = Command::new(binary())
        .current_dir(package_dir())
        .args(["clean", "--dry-run", "--manifest", "manifest.env"])
        .output()
        .expect("run clean dry-run");
    assert!(output.status.success());
    assert!(String::from_utf8_lossy(&output.stdout).contains("build/artifacts"));
}

#[test]
fn build_dry_run_is_reproducible() {
    let run = || {
        Command::new(binary())
            .current_dir(package_dir())
            .args(["build", "--dry-run", "--manifest", "manifest.env"])
            .output()
            .expect("run build dry-run")
    };
    let first = run();
    let second = run();
    assert!(first.status.success());
    assert!(second.status.success());
    assert_eq!(first.stdout, second.stdout);
}

#[test]
fn verify_error_includes_manifest_path() {
    let path = temp_manifest("opnsense_version = 26.7.11\n");
    let output = Command::new(binary())
        .args(["verify", "--manifest"])
        .arg(&path)
        .output()
        .expect("run verify");
    assert!(!output.status.success());
    let stderr = String::from_utf8_lossy(&output.stderr);
    assert!(stderr.contains("invalid manifest"), "{}", stderr);
    assert!(
        stderr.contains(path.to_str().expect("manifest path")),
        "{}",
        stderr
    );
    assert!(stderr.contains("missing required key"), "{}", stderr);
}

#[test]
fn build_reports_freebsd_requirement() {
    if std::env::consts::OS == "freebsd" {
        return;
    }
    let output = Command::new(binary())
        .current_dir(package_dir())
        .args(["build", "--manifest", "manifest.env"])
        .output()
        .expect("run build");
    assert!(!output.status.success());
    let stderr = String::from_utf8_lossy(&output.stderr);
    assert!(stderr.contains("FreeBSD 15.1"), "{}", stderr);
    assert!(stderr.contains("OPNSENSE_TOOLS_DIR"), "{}", stderr);
    assert!(stderr.contains("OPNSENSE_PLUGINS_DIR"), "{}", stderr);
}

#[test]
fn verify_missing_file_reports_path() {
    let path = PathBuf::from("/definitely/missing/oag-manifest.env");
    let output = Command::new(binary())
        .args(["verify", "--manifest"])
        .arg(&path)
        .output()
        .expect("run verify");
    assert!(!output.status.success());
    let stderr = String::from_utf8_lossy(&output.stderr);
    assert!(stderr.contains("cannot read"), "{}", stderr);
    assert!(
        stderr.contains(path.to_str().expect("manifest path")),
        "{}",
        stderr
    );
}

#[test]
fn unknown_command_fails_with_diagnostic() {
    let output = Command::new(binary())
        .arg("frobnicate")
        .output()
        .expect("run unknown command");
    assert!(!output.status.success());
    let stderr = String::from_utf8_lossy(&output.stderr);
    assert!(
        stderr.contains("unknown command `frobnicate`"),
        "{}",
        stderr
    );
}

#[test]
fn missing_manifest_value_fails_with_diagnostic() {
    let output = Command::new(binary())
        .args(["verify", "--manifest"])
        .output()
        .expect("run verify with missing value");
    assert!(!output.status.success());
    let stderr = String::from_utf8_lossy(&output.stderr);
    assert!(stderr.contains("--manifest requires a path"), "{}", stderr);
}
