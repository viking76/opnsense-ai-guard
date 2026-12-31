mod manifest;

use manifest::Manifest;
use std::{
    env, fs,
    path::{Path, PathBuf},
    process::{Command, ExitCode},
};

const DEFAULT_MANIFEST: &str = "build/manifest.env";

fn main() -> ExitCode {
    match run() {
        Ok(()) => ExitCode::SUCCESS,
        Err(error) => {
            eprintln!("error: {}", error);
            ExitCode::FAILURE
        }
    }
}

fn run() -> Result<(), String> {
    let args: Vec<String> = env::args().skip(1).collect();
    if args.is_empty() || matches!(args[0].as_str(), "--help" | "-h") {
        print_help();
        return Ok(());
    }
    if matches!(args[0].as_str(), "--version" | "-V") {
        println!("oag-build 0.1.0");
        return Ok(());
    }

    let command = args[0].as_str();
    if !["verify", "build", "test", "clean"].contains(&command) {
        return Err(format!("unknown command `{}`", command));
    }

    let (manifest_path, dry_run) = parse_options(&args[1..])?;
    let content = fs::read_to_string(&manifest_path)
        .map_err(|error| format!("cannot read {}: {}", manifest_path.display(), error))?;
    let manifest = Manifest::parse(&content)
        .map_err(|error| format!("invalid manifest {}: {}", manifest_path.display(), error))?;

    match command {
        "verify" => {
            println!("manifest OK: OPNsense {}", manifest.opnsense_version);
            Ok(())
        }
        "build" => build(&manifest, dry_run),
        "test" => test(dry_run),
        "clean" => clean(dry_run),
        _ => unreachable!(),
    }
}

fn parse_options(args: &[String]) -> Result<(PathBuf, bool), String> {
    let mut manifest_path = PathBuf::from(DEFAULT_MANIFEST);
    let mut dry_run = false;
    let mut index = 0;

    while index < args.len() {
        match args[index].as_str() {
            "--manifest" => {
                index += 1;
                let value = args
                    .get(index)
                    .ok_or_else(|| "--manifest requires a path".to_string())?;
                manifest_path = PathBuf::from(value);
            }
            "--dry-run" => dry_run = true,
            option => return Err(format!("unknown option `{}`", option)),
        }
        index += 1;
    }

    Ok((manifest_path, dry_run))
}

fn build(manifest: &Manifest, dry_run: bool) -> Result<(), String> {
    let tools_dir =
        env::var("OPNSENSE_TOOLS_DIR").unwrap_or_else(|_| "/usr/opnsense/tools".to_string());
    let plugins_dir =
        env::var("OPNSENSE_PLUGINS_DIR").unwrap_or_else(|_| "/usr/opnsense/plugins".to_string());

    if dry_run {
        println!("+ sh build/scripts/package-ai-guard.sh");
        println!("+ sh build/scripts/opnsense-update.sh");
        println!("+ sh build/scripts/opnsense-dvd.sh");
        return Ok(());
    }

    if env::consts::OS != "freebsd" {
        return Err(format!(
            "build requires a FreeBSD 15.1 RELEASE amd64 host; current OS is {}. OPNSENSE_TOOLS_DIR={} OPNSENSE_PLUGINS_DIR={}",
            env::consts::OS,
            tools_dir,
            plugins_dir
        ));
    }

    let package_env = [("OPNSENSE_PLUGINS_DIR", plugins_dir)];
    let update_env = [
        ("OPNSENSE_TOOLS_DIR", tools_dir.clone()),
        ("OPNSENSE_VERSION", manifest.opnsense_version.clone()),
    ];
    let dvd_env = [
        ("OPNSENSE_TOOLS_DIR", tools_dir),
        ("OPNSENSE_VERSION", manifest.opnsense_version.clone()),
        ("OPNSENSE_TIMESTAMP", manifest.timestamp.to_string()),
        ("OPNSENSE_ADDITIONS", "os-ai-guard".to_string()),
    ];

    run_script("build/scripts/package-ai-guard.sh", &package_env)?;
    run_script("build/scripts/opnsense-update.sh", &update_env)?;
    run_script("build/scripts/opnsense-dvd.sh", &dvd_env)?;
    println!("build completed; images are in the OPNsense tools images directory");
    Ok(())
}

fn test(dry_run: bool) -> Result<(), String> {
    let args = vec![
        "test".to_string(),
        "--manifest-path".to_string(),
        "build/Cargo.toml".to_string(),
    ];
    if dry_run {
        println!("+ cargo {}", args.join(" "));
        return Ok(());
    }

    run_command("cargo", &args)?;
    let script = Path::new("tests/build/run.sh");
    if script.exists() {
        run_command("sh", &["tests/build/run.sh".to_string()])?;
    }
    Ok(())
}

fn clean(dry_run: bool) -> Result<(), String> {
    for directory in ["build/artifacts", "build/work"] {
        let path = Path::new(directory);
        if dry_run {
            println!("would remove {}", path.display());
            continue;
        }
        if path.exists() {
            fs::remove_dir_all(path)
                .map_err(|error| format!("cannot remove {}: {}", path.display(), error))?;
            println!("removed {}", path.display());
        }
    }
    Ok(())
}

fn run_command(program: &str, args: &[String]) -> Result<(), String> {
    println!("+ {} {}", program, args.join(" "));
    let output = Command::new(program)
        .args(args)
        .output()
        .map_err(|error| format!("failed to start {}: {}", program, error))?;
    if output.status.success() {
        Ok(())
    } else {
        Err(format!(
            "command failed: {} {}\nexit code: {}\nstdout:\n{}\nstderr:\n{}",
            program,
            args.join(" "),
            output.status.code().unwrap_or(-1),
            String::from_utf8_lossy(&output.stdout),
            String::from_utf8_lossy(&output.stderr)
        ))
    }
}

fn run_script(script: &str, envs: &[(&str, String)]) -> Result<(), String> {
    println!("+ sh {}", script);
    let mut command = Command::new("sh");
    command.arg(script);
    for (key, value) in envs {
        command.env(key, value);
    }
    let output = command
        .output()
        .map_err(|error| format!("failed to start sh {}: {}", script, error))?;
    if output.status.success() {
        Ok(())
    } else {
        Err(format!(
            "script failed: sh {}\nexit code: {}\nstdout:\n{}\nstderr:\n{}",
            script,
            output.status.code().unwrap_or(-1),
            String::from_utf8_lossy(&output.stdout),
            String::from_utf8_lossy(&output.stderr)
        ))
    }
}

fn print_help() {
    println!(
        "oag-build 0.1.0\n\nUsage:\n  oag-build <command> [--manifest <path>] [--dry-run]\n\nCommands:\n  verify  Validate the build manifest\n  build   Build the custom DVD UEFI ISO\n  test    Run build and artifact tests\n  clean   Remove generated build artifacts"
    );
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn command_failure_includes_exit_code_stdout_and_stderr() {
        let error = run_command(
            "sh",
            &[
                "-c".to_string(),
                "echo diagnostic-out; echo diagnostic-err >&2; exit 3".to_string(),
            ],
        )
        .expect_err("command must fail");
        assert!(error.contains("exit code: 3"), "{}", error);
        assert!(error.contains("diagnostic-out"), "{}", error);
        assert!(error.contains("diagnostic-err"), "{}", error);
    }

    #[test]
    fn script_failure_includes_exit_code_and_stderr() {
        let directory =
            env::temp_dir().join(format!("oag-build-diagnostics-{}", std::process::id()));
        fs::create_dir_all(&directory).expect("create temp directory");
        let script = directory.join("fail.sh");
        fs::write(&script, "echo diagnostic-script >&2\nexit 7\n").expect("write script");
        let error =
            run_script(script.to_str().expect("script path"), &[]).expect_err("script must fail");
        assert!(error.contains("exit code: 7"), "{}", error);
        assert!(error.contains("diagnostic-script"), "{}", error);
        let _ = fs::remove_dir_all(directory);
    }
}
