# Security — Known Vulnerabilities in `sprout-track-fork`

This image is a hardened, rootless re-layer of the upstream
[`sprouttrack/sprout-track`](https://github.com/Oak-and-Sprout/sprout-track)
application onto Chainguard's Wolfi base. It is scanned on every push with
[Grype](https://github.com/anchore/grype) (severity cutoff `high`).

## TL;DR
The accepted findings live in the **upstream application** (its npm dependencies
and a bundled Go binary, copied verbatim from the upstream image's `/app`), not
in the Wolfi base image. They are deliberately NOT patched in this repo because
fixing them requires modifying the upstream application (rebuilding
`node_modules` / bumping the upstream release), which risks breaking the app and
is outside the scope of a hardening re-layer.

## Why we accept them
- The npm findings are inherited from the upstream application layer. This
  repo only re-layers and hardens the *runtime* (rootless, read-only rootfs,
  dropped capabilities); it does not rebuild the app.
- Every npm finding has an upstream fix available, but applying it here would
  mean forking/rebuilding the app — out of scope and potentially destabilizing.
- The application runs as a non-root user (UID 65532) under a read-only root
  filesystem with all capabilities dropped, which substantially reduces the
  exploitability of these server-side npm issues.

## Accepted findings (High)
> This section is **auto-generated** from [`.grype.yaml`](./.grype.yaml) by
> `gen-security-md.py`. To change what is accepted, edit `.grype.yaml` (the
> single source of truth); CI keeps this file in sync. Do not edit the list
> below by hand.

_Generated from `.grype.yaml` — 37 accepted vulnerability ID(s). Edit `.grype.yaml`, not this file._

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
| `GHSA-25h7-pfq9-p65f` | Accepted upstream npm vuln; see apps/sprout-track-fork/SECURITY.md |
| `GHSA-2x7j-588g-ccc2` | Accepted upstream npm vuln (nodemailer 9.0.5 in the fork's source tree); fixed in nodemailer 9.1.0, pending upstream bump. See apps/sprout-track-fork/SECURITY.md |
| `GHSA-35jp-ww65-95wh` | Accepted upstream npm vuln; see apps/sprout-track-fork/SECURITY.md |
| `GHSA-3f6p-5ww8-9rcr` | Accepted upstream npm vuln; see apps/sprout-track-fork/SECURITY.md |
| `GHSA-3g43-6gmg-66jw` | Accepted upstream npm vuln; see apps/sprout-track-fork/SECURITY.md |
| `GHSA-3jxr-9vmj-r5cp` | Accepted upstream npm vuln; see apps/sprout-track-fork/SECURITY.md |
| `GHSA-6chq-wfr3-2hj9` | Accepted upstream npm vuln; see apps/sprout-track-fork/SECURITY.md |
| `GHSA-777c-7fjr-54vf` | Accepted upstream npm vuln; see apps/sprout-track-fork/SECURITY.md |
| `GHSA-ggr8-5vv4-36mx` | Accepted upstream npm vuln; see apps/sprout-track-fork/SECURITY.md |
| `GHSA-hfxv-24rg-xrqf` | Accepted upstream npm vuln; see apps/sprout-track-fork/SECURITY.md |
| `GHSA-hmw2-7cc7-3qxx` | Accepted upstream npm vuln; see apps/sprout-track-fork/SECURITY.md |
| `GHSA-j5f8-grm9-p9fc` | Accepted upstream npm vuln; see apps/sprout-track-fork/SECURITY.md |
| `GHSA-mh99-v99m-4gvg` | Accepted upstream npm vuln; see apps/sprout-track-fork/SECURITY.md |
| `GHSA-p92q-9vqr-4j8v` | Accepted upstream npm vuln; see apps/sprout-track-fork/SECURITY.md |
| `GHSA-pf86-5x62-jrwf` | Accepted upstream npm vuln; see apps/sprout-track-fork/SECURITY.md |
| `GHSA-ph9p-34f9-6g65` | Accepted upstream npm vuln; see apps/sprout-track-fork/SECURITY.md |
| `GHSA-pmwg-cvhr-8vh7` | Accepted upstream npm vuln; see apps/sprout-track-fork/SECURITY.md |
| `GHSA-q8qp-cvcw-x6jj` | Accepted upstream npm vuln; see apps/sprout-track-fork/SECURITY.md |
| `GHSA-rf6f-7fwh-wjgh` | Accepted upstream npm vuln; see apps/sprout-track-fork/SECURITY.md |
| `GHSA-rgj7-g3m4-5g8c` | Accepted upstream npm vuln (sharp 0.35.3 in the fork's source tree); fixed in sharp 0.35.4, pending upstream bump. See apps/sprout-track-fork/SECURITY.md |
| `GHSA-rgw5-rvv9-x895` | Accepted upstream npm vuln; see apps/sprout-track-fork/SECURITY.md |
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
When the upstream `sprouttrack/sprout-track` ships a release with patched
dependencies (or when we choose to rebuild `node_modules` in the Dockerfile),
these entries should be removed from `.grype.yaml` and the image re-scanned.
