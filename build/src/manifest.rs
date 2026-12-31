use std::collections::BTreeMap;

pub const REQUIRED_KEYS: &[&str] = &[
    "opnsense_version",
    "core_commit",
    "src_commit",
    "ports_commit",
    "tools_commit",
    "plugins_commit",
    "freebsd_target",
    "build_host",
    "python",
    "suricata",
    "rust",
    "image_target",
    "uefi",
    "timestamp",
];

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct Manifest {
    pub opnsense_version: String,
    pub core_commit: String,
    pub src_commit: String,
    pub ports_commit: String,
    pub tools_commit: String,
    pub plugins_commit: String,
    pub freebsd_target: String,
    pub build_host: String,
    pub python: String,
    pub suricata: String,
    pub rust: String,
    pub image_target: String,
    pub uefi: bool,
    pub timestamp: u64,
}

impl Manifest {
    pub fn parse(content: &str) -> Result<Self, String> {
        let mut values = BTreeMap::new();

        for (index, raw_line) in content.lines().enumerate() {
            let line = raw_line.trim();
            if line.is_empty() || line.starts_with('#') {
                continue;
            }

            let (key, value) = line
                .split_once('=')
                .ok_or_else(|| format!("line {}: expected `key = value`", index + 1))?;
            let key = key.trim();
            let value = value.trim();

            if key.is_empty() {
                return Err(format!("line {}: empty key", index + 1));
            }
            if !REQUIRED_KEYS.contains(&key) {
                return Err(format!("line {}: unknown key `{}`", index + 1, key));
            }
            if values.contains_key(key) {
                return Err(format!("line {}: duplicate key `{}`", index + 1, key));
            }

            let value = if value.len() >= 2 && value.starts_with('"') && value.ends_with('"') {
                value[1..value.len() - 1].to_string()
            } else {
                value.to_string()
            };
            values.insert(key.to_string(), value);
        }

        for key in REQUIRED_KEYS {
            if !values.contains_key(*key) {
                return Err(format!("missing required key `{}`", key));
            }
        }

        let get = |key: &str| values.get(key).cloned().expect("required key");
        let uefi = match get("uefi").as_str() {
            "true" => true,
            "false" => false,
            other => return Err(format!("invalid `uefi` value `{}`", other)),
        };
        let timestamp = get("timestamp")
            .parse::<u64>()
            .map_err(|_| "invalid `timestamp`: expected an integer".to_string())?;

        let manifest = Self {
            opnsense_version: get("opnsense_version"),
            core_commit: get("core_commit"),
            src_commit: get("src_commit"),
            ports_commit: get("ports_commit"),
            tools_commit: get("tools_commit"),
            plugins_commit: get("plugins_commit"),
            freebsd_target: get("freebsd_target"),
            build_host: get("build_host"),
            python: get("python"),
            suricata: get("suricata"),
            rust: get("rust"),
            image_target: get("image_target"),
            uefi,
            timestamp,
        };
        manifest.validate()?;
        Ok(manifest)
    }

    pub fn validate(&self) -> Result<(), String> {
        if self.image_target != "dvd" {
            return Err(format!(
                "unsupported `image_target` `{}`",
                self.image_target
            ));
        }
        if !self.uefi {
            return Err("`uefi` must be true for DVD images".to_string());
        }
        if self.timestamp == 0 {
            return Err("`timestamp` must be greater than zero".to_string());
        }

        for (name, value) in [
            ("core_commit", &self.core_commit),
            ("src_commit", &self.src_commit),
            ("ports_commit", &self.ports_commit),
            ("tools_commit", &self.tools_commit),
            ("plugins_commit", &self.plugins_commit),
        ] {
            if !valid_commit(value) {
                return Err(format!(
                    "invalid `{}`: expected 40 lowercase hexadecimal characters",
                    name
                ));
            }
        }

        for (name, value) in [
            ("opnsense_version", &self.opnsense_version),
            ("freebsd_target", &self.freebsd_target),
            ("build_host", &self.build_host),
            ("python", &self.python),
            ("suricata", &self.suricata),
            ("rust", &self.rust),
        ] {
            if value.trim().is_empty() {
                return Err(format!("`{}` must not be empty", name));
            }
        }

        Ok(())
    }
}

fn valid_commit(value: &str) -> bool {
    value.len() == 40
        && value
            .bytes()
            .all(|byte| byte.is_ascii_digit() || (b'a'..=b'f').contains(&byte))
}

#[cfg(test)]
mod tests {
    use super::*;

    const VALID: &str = include_str!("../manifest.env");

    #[test]
    fn parses_valid_manifest() {
        let manifest = Manifest::parse(VALID).expect("valid manifest");
        assert_eq!(manifest.opnsense_version, "26.7.11");
        assert_eq!(manifest.python, "3.13");
        assert_eq!(manifest.rust, "1.98.1");
        assert!(manifest.uefi);
        assert_eq!(manifest.timestamp, 1783942495);
    }

    #[test]
    fn rejects_missing_key() {
        let content = VALID
            .lines()
            .filter(|line| !line.starts_with("suricata"))
            .collect::<Vec<_>>()
            .join("\n");
        let error = Manifest::parse(&content).expect_err("missing key must fail");
        assert!(error.contains("suricata"));
    }

    #[test]
    fn rejects_invalid_commit() {
        let content = VALID.replacen(
            "core_commit = 92892df20aa292957c5609b75c0d7c2bfd29ada6",
            "core_commit = xyz",
            1,
        );
        let error = Manifest::parse(&content).expect_err("invalid commit must fail");
        assert!(error.contains("core_commit"));
    }

    #[test]
    fn rejects_false_uefi() {
        let content = VALID.replace("uefi = true", "uefi = false");
        let error = Manifest::parse(&content).expect_err("false UEFI must fail");
        assert!(error.contains("uefi"));
    }

    #[test]
    fn rejects_unknown_key() {
        let content = format!("{}\nunknown = value\n", VALID);
        let error = Manifest::parse(&content).expect_err("unknown key must fail");
        assert!(error.contains("unknown key"));
    }

    #[test]
    fn accepts_quoted_values() {
        let content = VALID.replace(
            "freebsd_target = 15.1 RELEASE-p8",
            "freebsd_target = \"15.1 RELEASE-p8\"",
        );
        assert!(Manifest::parse(&content).is_ok());
    }

    #[test]
    fn rejects_duplicate_key() {
        let content = format!("{}\nopnsense_version = 26.7.11\n", VALID);
        let error = Manifest::parse(&content).expect_err("duplicate key must fail");
        assert!(error.contains("duplicate key"), "{}", error);
    }

    #[test]
    fn rejects_invalid_timestamp() {
        let content = VALID.replace("timestamp = 1783942495", "timestamp = not-a-number");
        let error = Manifest::parse(&content).expect_err("invalid timestamp must fail");
        assert!(error.contains("invalid `timestamp`"), "{}", error);
    }

    #[test]
    fn rejects_zero_timestamp() {
        let content = VALID.replace("timestamp = 1783942495", "timestamp = 0");
        let error = Manifest::parse(&content).expect_err("zero timestamp must fail");
        assert!(error.contains("greater than zero"), "{}", error);
    }

    #[test]
    fn rejects_unsupported_image_target() {
        let content = VALID.replace("image_target = dvd", "image_target = usb");
        let error = Manifest::parse(&content).expect_err("unsupported image target must fail");
        assert!(error.contains("unsupported `image_target`"), "{}", error);
    }

    #[test]
    fn rejects_empty_required_value() {
        let content = VALID.replace("python = 3.13", "python =");
        let error = Manifest::parse(&content).expect_err("empty value must fail");
        assert!(error.contains("must not be empty"), "{}", error);
    }

    #[test]
    fn rejects_line_without_equals() {
        let content = format!("{}\nthis is invalid\n", VALID);
        let error = Manifest::parse(&content).expect_err("invalid line must fail");
        assert!(error.contains("expected `key = value`"), "{}", error);
    }

    #[test]
    fn rejects_empty_key() {
        let content = format!("{}\n = value\n", VALID);
        let error = Manifest::parse(&content).expect_err("empty key must fail");
        assert!(error.contains("empty key"), "{}", error);
    }
}
