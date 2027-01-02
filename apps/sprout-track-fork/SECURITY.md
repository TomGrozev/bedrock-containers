# Security — Known Vulnerabilities in `sprout-track-fork`

This image is a hardened, rootless re-layer of the upstream
[`sprouttrack/sprout-track`](https://github.com/Oak-and-Sprout/sprout-track)
application onto Chainguard's Wolfi base. It is scanned on every push with
[Grype](https://github.com/anchore/grype) (severity cutoff `high`).

## TL;DR
The Dockerfile upgrades vulnerable npm packages with `patch-deps.js`, then rebuilds
the app, because the app's `.next` output holds its own copies of them. The accepted
findings that remain are in the application (two npm packages and a bundled Go
binary), not in the Wolfi base image.

## Why we accept them
- `deepmerge-ts` merges only this app's own Prisma config, and the fix is a new
  major version.
- `mysql2` is not used: the app runs on SQLite or PostgreSQL.
- The Go findings need a new build of the Go binary from its own project.
- The application runs as a non-root user (UID 65532) under a read-only root
  filesystem with all capabilities dropped, which substantially reduces the
  exploitability of these issues.

## Accepted findings (High)
> This section is **auto-generated** from [`.grype.yaml`](./.grype.yaml) by
> `gen-security-md.py`. To change what is accepted, edit `.grype.yaml` (the
> single source of truth); CI keeps this file in sync. Do not edit the list
> below by hand.

_Generated from `.grype.yaml` — 18 accepted vulnerability ID(s). Edit `.grype.yaml`, not this file._

| Vulnerability ID | Reason |
| --- | --- |
| `CVE-2026-33818` | Accepted upstream Go stdlib vuln (app binary built with go1.26.4); fixed in Go *1.26.6, pending upstream rebuild. See apps/sprout-track-fork/SECURITY.md |
| `CVE-2026-39822` | Accepted upstream Go stdlib vuln (app binary built with go1.26.4); fixed in Go *1.26.6, pending upstream rebuild. See apps/sprout-track-fork/SECURITY.md |
| `CVE-2026-46600` | Accepted upstream Go stdlib vuln (app binary built with go1.26.4); fixed in Go *1.26.6, pending upstream rebuild. See apps/sprout-track-fork/SECURITY.md |
| `CVE-2026-56853` | Accepted upstream Go stdlib vuln (app binary built with go1.26.4); fixed in Go *1.26.6, pending upstream rebuild. See apps/sprout-track-fork/SECURITY.md |
| `CVE-2026-56859` | Accepted upstream Go stdlib vuln (app binary built with go1.26.4); fixed in Go *1.26.6, pending upstream rebuild. See apps/sprout-track-fork/SECURITY.md |
| `CVE-2026-56862` | Accepted upstream Go stdlib vuln (app binary built with go1.26.4); fixed in Go *1.26.6, pending upstream rebuild. See apps/sprout-track-fork/SECURITY.md |
| `CVE-2026-56864` | Accepted upstream Go stdlib vuln (app binary built with go1.26.4); fixed in Go *1.26.6, pending upstream rebuild. See apps/sprout-track-fork/SECURITY.md |
| `CVE-2026-56865` | Accepted upstream Go stdlib vuln (app binary built with go1.26.4); fixed in Go *1.26.6, pending upstream rebuild. See apps/sprout-track-fork/SECURITY.md |
| `GHSA-3f6p-5ww8-9rcr` | Accepted upstream npm vuln; see apps/sprout-track-fork/SECURITY.md |
| `GHSA-ggr8-5vv4-36mx` | Accepted upstream npm vuln; see apps/sprout-track-fork/SECURITY.md |
| `GO-2026-4970` | Accepted upstream Go stdlib vuln (app binary built with go1.26.4); fixed in Go *1.26.6, pending upstream rebuild. See apps/sprout-track-fork/SECURITY.md |
| `GO-2026-5026` | Accepted upstream Go stdlib vuln (app binary built with go1.26.4); fixed in Go *1.26.6, pending upstream rebuild. See apps/sprout-track-fork/SECURITY.md |
| `GO-2026-5942` | Accepted upstream Go stdlib vuln (app binary built with go1.26.4); fixed in Go *1.26.6, pending upstream rebuild. See apps/sprout-track-fork/SECURITY.md |
| `GO-2026-5970` | Accepted upstream Go module vuln (golang.org/x/text vendored in app binary); not patchable here without rebuilding the app. See apps/sprout-track-fork/SECURITY.md |
| `GO-2026-5972` | Accepted upstream Go stdlib vuln (app binary built with go1.26.4); fixed in Go *1.26.6, pending upstream rebuild. See apps/sprout-track-fork/SECURITY.md |
| `GO-2026-6088` | Accepted upstream Go stdlib vuln (app binary built with go1.26.4); fixed in Go *1.26.6, pending upstream rebuild. See apps/sprout-track-fork/SECURITY.md |
| `GO-2026-6089` | Accepted upstream Go stdlib vuln (app binary built with go1.26.4); fixed in Go *1.26.6, pending upstream rebuild. See apps/sprout-track-fork/SECURITY.md |
| `GO-2026-6090` | Accepted upstream Go stdlib vuln (app binary built with go1.26.4); fixed in Go *1.26.6, pending upstream rebuild. See apps/sprout-track-fork/SECURITY.md |


## How this is enforced
- A curated, app-scoped `.grype.yaml` ignore list suppresses these **specific**
  vulnerability IDs during scanning, each with a `reason` pointing here. CI then
  counts the remaining `high`/`critical` findings and applies the publish rule
  in [CONTRIBUTING.md](../../CONTRIBUTING.md#ci) to publish or block the image.
- Grype prints suppressed findings (with the reason) in the CI scan log, and a
  pull-request comment summarizes the scan.

## Re-evaluating
When upstream ships newer dependencies, raise the versions in `patch-deps.js`, or
remove the packages that no longer need a patch. Remove fixed entries from
`.grype.yaml` and scan the image again.
