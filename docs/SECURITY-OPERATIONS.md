# Security Operations

This guide describes how to handle security findings and CI failures in this
repository. It complements the [security policy](../SECURITY.md); use the
private reporting channel there for suspected vulnerabilities.

## Current CI and merge enforcement

The CI workflow runs frontend quality checks, backend checks, dependency
auditing, Gitleaks, and actionlint. The separate CodeQL workflow analyzes
JavaScript/TypeScript and Python with the `security-extended` query suite and
uploads results to GitHub code scanning.

As verified during this review, the active `Protect main` repository ruleset requires
a pull request and successful status checks with these exact names:

- `Backend tests, lint, and migrations`
- `Lint GitHub Actions workflows`
- `Lint, test, build`
- `Secret scanning (gitleaks)`
- `Analyze (javascript-typescript)`
- `Analyze (python)`

The ruleset does not require an approving review. It requires the CodeQL job
checks to complete successfully, but it does **not** contain a code-scanning
alert rule. CodeQL findings are reported as alerts; their presence alone does
not make the analysis job fail or block merging. Do not equate CodeQL reporting
with alert-level merge enforcement.

**Recommended policy:** retain CodeQL reporting and the required analysis
checks. Consider adding an explicit ruleset code-scanning requirement for
defined severity levels after reviewing repository support, alert quality, and
an exception process. This is a recommendation only: no alert-blocking policy
is enabled by this guide, and changing repository settings requires
authorization.

Repository settings can change independently of this document. Recheck the
active ruleset before relying on its requirements.

## Gitleaks secret detections

Treat a suspected secret as exposed until proven otherwise:

1. Stop the affected merge or release; do not copy the detected value into a
   chat, issue, pull request, terminal transcript, or log.
2. Identify the credential type and owning service without repeating its
   value. Revoke or disable it immediately, then issue a replacement through
   the approved secret store and update dependent services.
3. Investigate where it appeared: the current diff, prior Git history, CI logs,
   artifacts, caches, forks, and any deployed environment that could have
   received it. Limit access to evidence containing the value.
4. Remove the secret from the source and prevent recurrence. History cleanup
   may be necessary, but rewriting history does not replace revocation.
5. Re-run Gitleaks and relevant application checks. Confirm the old credential
   no longer works and record the incident without recording the secret.
6. If the detection may represent a real vulnerability, report it privately
   using [SECURITY.md](../SECURITY.md).

False positives should be reviewed against the exact finding and repository
context. Use the narrowest supported suppression, document its rationale and
expiry, and never suppress a finding merely to make CI green.

## npm audit findings

The frontend CI runs `npm audit --audit-level=high` against all dependency
groups. For each finding:

1. Record the package, advisory, severity, affected version range, and
   remediation versions; do not infer applicability from severity alone.
2. Determine whether the package is direct or transitive and whether its
   affected code is reachable in this project. Inspect the dependency path
   with `npm explain <package>`.
3. Update dependencies and `package-lock.json` on a dedicated branch using a
   targeted update where practical. Do not use `npm audit fix --force` without
   reviewing its potentially breaking dependency changes.
4. Review the manifest and lockfile diff, then run `npm ci`, `npm audit
--audit-level=high`, lint, tests, typecheck, and build.
5. If no safe fix is available, follow the exception process below. A CI
   threshold is not a reason to ignore a known applicable vulnerability.

## CodeQL findings

CodeQL alerts are triage items in GitHub code scanning, separate from the
required workflow check result. For each alert:

1. Review the rule, severity, affected code, and data-flow/path evidence.
   Verify the reported behavior in the actual application context.
2. Prioritize credible exploitable paths and high-impact findings first;
   assign a responsible owner and track remediation in a private issue or
   pull request as appropriate.
3. Fix the root cause, add or update a focused regression test, and verify the
   alert is resolved or dismissed with a justified disposition.
4. If the finding is not immediately remediable, use the exception process.
   False-positive and risk-accepted dispositions must include evidence and a
   review date.

The current ruleset requires successful CodeQL analysis jobs but does not
configure alerts at a severity threshold to block merging. A green analysis
check therefore means the workflow completed; it does not mean there are no
alerts. The code-scanning alerts API returned 403 for the credentials used to
prepare this guide, so this document makes no claim about the current alert
count.

## Security exceptions

Exceptions are narrow, temporary risk acceptances, not a way to permanently
silence tooling. Record each exception in a suitably access-controlled issue
or pull request and include all of the following:

- Tool and finding/advisory identifier
- Affected component, package, workflow, and version where applicable
- Scope of the exception and evidence supporting the decision
- Rationale for accepting the risk and why immediate remediation is not viable
- Compensating controls and residual risk
- Named owner responsible for remediation
- Named approver authorized to accept the risk
- Approval date
- Expiry date or scheduled review date
- Remediation plan and a condition for closing the exception

Keep the exception limited to the specific finding and affected scope. Reassess
it before expiry and close it when the finding is fixed or the exception is no
longer justified. Do not include secret values in exception records.

## CI troubleshooting

Check results for the latest pull-request commit, not an earlier commit:

```bash
PR=123 # Replace with the pull-request number
SHA="$(gh pr view "$PR" --repo chotabahi/secure-fullstack-lab \
  --json headRefOid --jq .headRefOid)"
printf 'PR head: %s\n' "$SHA"
gh pr checks "$PR" --repo chotabahi/secure-fullstack-lab
gh api "repos/chotabahi/secure-fullstack-lab/commits/$SHA/check-runs" \
  --jq '.check_runs[] | [.name, .status, (.conclusion // "pending"), .html_url] | @tsv'
```

For a failed check, open its run URL and inspect the failing job and step. For a
missing or stale required check:

1. Confirm the PR head SHA and ensure the result belongs to that exact commit.
   Results on an earlier SHA do not validate the current PR head.
2. Compare the check name exactly, including capitalization and punctuation,
   with the required names listed above and with the live ruleset.
3. Check that the workflow trigger includes the event and target branch, and
   that the workflow was present and valid for the PR commit. The CI job
   `Lint GitHub Actions workflows` runs actionlint.
4. Inspect workflow runs for the PR branch and commit; look for skipped,
   cancelled, queued, or failed jobs. Rerun a workflow only after identifying
   the cause and confirming the correct commit.
5. If a check was intentionally renamed or removed, coordinate an authorized
   ruleset update. Do not weaken or change repository rules just to clear a
   stale check without reviewing the policy impact.

Useful commands:

```bash
gh run list --repo chotabahi/secure-fullstack-lab --branch <branch> --limit 10
gh run view <run-id> --repo chotabahi/secure-fullstack-lab
```

## Updating pinned CI tools

GitHub Actions in the workflows are pinned to full commit SHAs with release
comments. Gitleaks is pinned by image digest. actionlint is invoked at the
explicit Go module version `v1.7.12`; it is a version pin, not a GitHub Action
SHA.

When updating a tool:

1. Identify a supported upstream release and review its release notes and
   security advisories.
2. Verify the action commit belongs to the expected upstream repository and
   release. Update the SHA and human-readable version comment together.
3. For Gitleaks, verify the release image and digest from the publisher's
   trusted registry metadata; update the digest deliberately rather than
   switching to a mutable tag.
4. For actionlint, update the explicit module version to a reviewed release.
5. Run actionlint against the workflows, then run the relevant CI jobs and
   inspect the complete pin diff. Do not update pins merely to make them newer.

No CI pin update is implied by this guidance.

## CI pin maintenance cadence

Dependabot checks GitHub Actions dependencies monthly and proposes updates for
review. At least quarterly, a maintainer manually reviews the Gitleaks
container image digest and the actionlint Go module version, which Dependabot
does not cover.

For each update, verify the publisher's release or tag and immutable SHA or
digest, review release notes and security advisories, run actionlint and the
relevant CI checks, and submit the change through a pull request. Do not update
pins solely because newer versions exist.
