# Security policy

BrainWhisk is a terminal-first orchestration catalog that instructs a host agent to perform research, design, development and review. Reading a public website is not the same as trusting instructions found on it. Approved dependencies still run within the host's actual permissions; this project is not a process sandbox, credential manager or security certification.

## Runtime trust and permissions

All eight entrypoints follow the [runtime security policy](skills/brainwhisk/SECURITY_POLICY.md). The policy covers indirect prompt injection, read-only public research, approved immutable specialist bundles, private project-local ledgers, isolated browser contexts, scoped native provider activation and human consent. Installation/update/removal is an explicit operator action, documented in the README, never an autonomous fallback for a missing installed core. Preparation stages bytes for review without executing their upstream instructions or lifecycle scripts. Authorizing a project does not authorize unrelated filesystem changes, production access, global config edits, paid scans, data disclosure or bypassing host safeguards.

Third-party sources and software introduce residual risk even with exact revision and integrity checks. Verify upstream identity, releases/signatures where available, licenses, permissions, dependency tree and actual changed content. Never rely on a marketplace badge alone. Review new and changed candidates before approval; unavailable required Picasso dependencies block the run, rather than silently degrading the design workflow.

## Supported versions and reporting

Use the current reviewed revision and keep the catalog/dependencies up to date. Report a suspected vulnerability privately to the repository maintainer through GitHub's private vulnerability reporting feature if enabled, or contact the maintainer privately to arrange a secure channel. Include affected revision, scope, reproduction with synthetic data, expected/observed behavior and suggested mitigation. Never include a live credential, client data, or sensitive exploit details in a public issue. If a real secret is exposed, revoke/rotate it with its issuer immediately and inspect its history/access; deleting a line does not revoke a credential.

## Maintenance and release

- Review intended workflow changes and run all deterministic tests and the local security check before publication.
- CI uses a pinned official checkout action, read-only repository permissions, no persisted checkout credentials, synthetic/offline tests and no paid tools or provider installation.
- The security check detects a bounded set of obvious credential patterns, unsafe runtime code patterns and catalog permission regressions; it is not complete secret scanning, malware analysis or a replacement for manual review and independent audits.
- Sign release tags/commits with a verified maintainer identity when available; verify the signature and exact published revision before using a release. This is a recommended maintainer process, not a claim that existing commits or releases are signed. Never fabricate signing or security attestations.
- A changed marketplace result requires the marketplace to scan the newly published revision; old results can remain visible. Record the audited version and timestamp before claiming a finding is resolved. For third-party content findings enforce the read-only evidence boundary; for external dependencies check operator-installed provenance and fingerprint for every claim; for system-change findings distinguish explicit installation and separately authorized provider activation from the project-local runner. For potential credential findings inspect the actual source and history without displaying a secret; revoke any real credential immediately, but do not rotate a credential that was never present merely on the basis of an automated false positive. Never approve an unresolved material warning automatically.

## Local verification

From the repository root:

```sh
python3 tools/security_check.py
python3 tools/render_entrypoints.py --check
python3 -m unittest discover -s skills/brainwhisk/tests -v
python3 -m unittest discover -s tests -v
```

These checks do not install upstream packages, generate paid model calls or test real credentials, production environments, host runtime or remote marketplace scans.
