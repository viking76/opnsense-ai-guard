# Security review

## Findings and mitigations

- **No external AI calls**: the AI service reads only local EVE JSON and firewall logs.
- **No automatic blocking**: the AI service exposes analysis and validation only; IPS remains native Suricata with administrator-validated rules.
- **Command injection**: plugin API arguments are escaped with `escapeshellarg` before execution.
- **XSS**: the administration view renders analysis text with jQuery `.text()`.
- **Authentication and ACL**: plugin endpoints use OPNsense authentication and the `os-ai-guard` ACL.
- **Validation journal**: confirmations and dismissals are stored with administrator identity and timestamp.
- **Secrets**: the build manifest contains versions and commit pins only, no credentials.

## Remaining validation

PHP plugin execution and OPNsense ACL behavior must be validated on an OPNsense 26.7.11 appliance.
