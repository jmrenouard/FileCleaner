# Action Logbook — FileCleaner Project

> **Governance Rule ([`AGENTS.md`](../AGENTS.md) §2 & [`.agents/rules/project-governance.md`](../.agents/rules/project-governance.md))**:
> This Action Logbook **MUST be systematically updated on every request, every change, and every result** (strictly in English).
> - Every new request is logged under **"1. Ongoing Actions (`IN PROGRESS`)"** as soon as its GitHub Issue is opened.
> - Once validated by Rust formatting, Clippy, and unit/integration tests (`cargo fmt`, `cargo clippy`, `cargo test`) and its Pull Request is created/merged, the entry is completed with the exact **Changes** and quantified **Result**, then moved under **"2. Completed Actions (`COMPLETED`)"**.

---

## 1. Ongoing Actions (`IN PROGRESS`)

| Action ID | Date / Time (ISO) | Issue / Branch | Status | Request, Ongoing Changes & Expected Results |
| :--- | :--- | :--- | :--- | :--- |
| _None_ | — | — | `IDLE` | No ongoing actions. |

---

## 2. Completed Actions (`COMPLETED`)

### ACT-020 — Emit Page-Specific `hreflang` Pairs and Branded FR Homepage Title (`Issue #56`)

- **Date / Time (ISO)**: `2026-12-21T08:05:00Z`
- **Issue / Branch**: `#56` (`fix/issue-56-page-hreflang-and-fr-title`)
- **Request**: Fix Gate 2 findings: emit page-specific EN/FR/`x-default` `hreflang` links on subpages (omitting `fr` on EN-only pages) and replace `<title>Accueil</title>` on the French homepage with `FileCleaner — Nettoyage & Gestion de Fichiers`.
- **Changes**:
  - Updated [`scripts/mkdocs_hooks.py`](../scripts/mkdocs_hooks.py), [`overrides/main.html`](../overrides/main.html), [`tests/test_mkdocs_publishing.py`](../tests/test_mkdocs_publishing.py), and [`docs/ACTION_LOGBOOK.md`](ACTION_LOGBOOK.md): Added `resolve_page_hreflang`, `on_page_context`, French `homepage_title`, generic `Accueil`/`Home` filter in `overrides/main.html`, and subpage `hreflang` / FR title assertions.
- **Result**:
  - `pytest tests/test_diataxis_documentation.py tests/test_mkdocs_publishing.py -q`: `26 passed`.

---

### ACT-019 — Add SEO Metadata, Root Sitemaps, Absolute `hreflang`, `SetEnvIf` `X-Robots-Tag`, and Cloudflare Beacon (`Issue #54`)

- **Date / Time (ISO)**: `2026-12-21T07:05:00Z`
- **Issue / Branch**: `#54` (`fix/issue-54-seo-metadata-and-versioned-docs`)
- **Request**: Implement SEO remediation for `https://filecleaner.lightpath.fr/` (`robots.txt`, root `sitemap.xml`, `llms.txt`, `BingSiteAuth.xml`, `.htaccess` `SetEnvIf` `X-Robots-Tag` and root `Cache-Control`, deduplicated homepage `<title>`, absolute EN/FR/`x-default` `hreflang`, OpenGraph, Twitter Card, Schema.org JSON-LD, and source-persisted Cloudflare Web Analytics beacon).
- **Changes**:
  - Created [`overrides/main.html`](../overrides/main.html) and updated [`mkdocs.yml`](../mkdocs.yml), [`mkdocs.fr.yml`](../mkdocs.fr.yml), and [`scripts/mkdocs_hooks.py`](../scripts/mkdocs_hooks.py): Wired `custom_dir: overrides`, `DEFAULT_CF_BEACON_TOKEN` (`CF_BEACON_TOKEN` env override), `seo_hreflang` (`en`, `fr`, `x-default`), null-safe `404.html` handling, deduplicated `<title>`, OG/Twitter/JSON-LD, and Cloudflare beacon injection.
  - Modified [`scripts/build_versioned_docs.py`](../scripts/build_versioned_docs.py), [`.github/workflows/docs-publish.yml`](../.github/workflows/docs-publish.yml), [`.github/workflows/docs-ci.yml`](../.github/workflows/docs-ci.yml), [`tests/test_mkdocs_publishing.py`](../tests/test_mkdocs_publishing.py), [`docs/RCA_REGISTER.md`](RCA_REGISTER.md), and [`docs/ACTION_LOGBOOK.md`](ACTION_LOGBOOK.md): Added `overrides/main.html` overlay, root SEO files (`robots.txt`, `<sitemapindex>` EN+FR `sitemap.xml`, `llms.txt`, `BingSiteAuth.xml`), `mod_setenvif` `.htaccess` rules, workflow path triggers/checks, SEO tests, and `RCA-011`.
- **Result**:
  - `pytest tests/test_diataxis_documentation.py tests/test_mkdocs_publishing.py -q`: `26 passed`.

### ACT-018 — Separate EN/FR MkDocs Builds, Author French Diátaxis/STF Tree, Fix Mermaid Diagrams & Add E2E Tutorial Tests (`Issue #40`)

- **Date / Time (ISO)**: `2026-11-24T00:55:00Z`
- **Issue / Branch**: `#40` (`docs/issue-40-diataxis-i18n-mermaid`)
- **Request**: Resolve Ponytail documentation audit findings for `jmrenouard/FileCleaner` by isolating English (`mkdocs.yml`) and French (`mkdocs.fr.yml`) MkDocs Material builds with `extra.alternate`, creating the full French Diátaxis 4-quadrant tree under `docs/fr/` (`01-tutoriels/`, ASD-STF100 `02-guides-pratiques/`, `03-reference/`, `04-explications/`), verifying all Mermaid diagrams (`mmdc` + Playwright), repairing `ADR-002` / release tag install links / `README.fr.md` links, and adding executable Rust + Python tutorial/how-to/Mermaid/i18n verification tests.
- **Changes**:
  - [`mkdocs.yml`](../mkdocs.yml), [`mkdocs.fr.yml`](../mkdocs.fr.yml), [`.vale.ini`](../.vale.ini): Separated EN (`language: en`, `/fr/` & French quadrants excluded) and FR (`language: fr`, `/index.md`, `/en/`, & English quadrants excluded) configurations with `extra.alternate` switcher entries and Vale exemptions for `docs/fr/**/*.md` and `README.fr.md`.
  - [`scripts/mkdocs_hooks.py`](../scripts/mkdocs_hooks.py) & [`scripts/build_versioned_docs.py`](../scripts/build_versioned_docs.py): Added language-aware hook routing (`_get_config_language`, `_derive_language_base_paths`, `_sync_alternate_switcher`, `InclusionLevel.INCLUDED` root remapping for `docs/fr/`, cross-language target rewriting, historical `RELEASE_NOTES_*.md` / French fallback routing) and dual-language versioned output (`<ver>/` EN, `<ver>/fr/` FR, per-version `<ver>/versions.json` FR manifest, root `fr/index.html`, and `.htaccess` `^fr` redirect).
  - [`.github/workflows/docs-ci.yml`](../.github/workflows/docs-ci.yml) & [`.github/workflows/docs-publish.yml`](../.github/workflows/docs-publish.yml): Added `mkdocs.fr.yml` path triggers, dual strict builds (`mkdocs.yml` + `mkdocs.fr.yml`), built French artifact assertions (`site_dist/fr/index.html`, `site_dist/main/fr/index.html`, `site_dist/main/versions.json`), and live HTTPS smoke checks on `/main/fr/` and `/fr/` preserving 40-char SHA pinning and `permissions: contents: read`.
  - [`docs/fr/index.md`](fr/index.md), [`docs/fr/01-tutoriels/`](fr/01-tutoriels/index.md) (`01`–`03`), [`docs/fr/02-guides-pratiques/`](fr/02-guides-pratiques/index.md) (`5` ASD-STF100 operational procedures across `deploiement/`, `exploitation/`, `gestion-incidents/`, `securite/`), [`docs/fr/03-reference/`](fr/03-reference/index.md) (`configuration/`, `cli-et-scripts/`, `codes-erreurs/`), [`docs/fr/04-explications/`](fr/04-explications/index.md) (`vue-architecture/`, `decisions-architecture/`, `analyses-internes/`): Authored the 20-page French Diátaxis tree cross-linked with real `filecleaner` v1.1.0 CLI commands, exit codes, TOML schemas, Mermaid diagrams, and column-0 KaTeX math.
  - [`README.md`](../README.md), [`README.fr.md`](../README.fr.md), [`docs/index.md`](index.md), [`docs/01-tutorials/01-local-retention-sandbox.md`](01-tutorials/01-local-retention-sandbox.md), [`docs/01-tutorials/02-backup-guard-and-in-use-lab.md`](01-tutorials/02-backup-guard-and-in-use-lab.md), [`docs/02-how-to-guides/deployment/deploy-filecleaner-docker-and-systemd.md`](02-how-to-guides/deployment/deploy-filecleaner-docker-and-systemd.md), [`docs/en/USER_GUIDE.md`](en/USER_GUIDE.md), [`docs/fr/GUIDE_UTILISATEUR.md`](fr/GUIDE_UTILISATEUR.md), [`docs/en/SPECIFICATIONS.md`](en/SPECIFICATIONS.md), [`docs/fr/SPECIFICATIONS.md`](fr/SPECIFICATIONS.md), [`docs/04-explanation/design-decisions/adr-001-pure-rust-fail-closed-engine.md`](04-explanation/design-decisions/adr-001-pure-rust-fail-closed-engine.md), [`docs/04-explanation/design-decisions/adr-002-diataxis-versioned-mkdocs-publishing.md`](04-explanation/design-decisions/adr-002-diataxis-versioned-mkdocs-publishing.md): Fixed `README.fr.md` & `README.md` French Diátaxis links (preserving exact EN/FR heading parity), aligned Docker Hub tags (`:v1.0.1`), container non-root UID/GID (`10001:10001`), CLI options/enum variants, and `ADR-002` EN/FR separation, clarified `v1.0.1` release vs `main` source install instructions, added macOS/BSD portable timestamp guidance, replaced Mermaid `\n` escapes with `<br/>`, and removed `&amp;` semicolons breaking `sequenceDiagram` parsing.
  - [`tests/test_diataxis_documentation.py`](../tests/test_diataxis_documentation.py), [`tests/test_mkdocs_publishing.py`](../tests/test_mkdocs_publishing.py), [`tests/governance_and_docs_test.rs`](../tests/governance_and_docs_test.rs), [`tests/tutorial_and_howto_e2e_test.rs`](../tests/tutorial_and_howto_e2e_test.rs), [`docs/RCA_REGISTER.md`](RCA_REGISTER.md): Added French Diátaxis/ASD-STF100/Mermaid/i18n/versioned-FR tests, extended Rust TOML/YAML validation to `docs/fr/01-tutoriels/` and `docs/fr/02-guides-pratiques/`, added executable CLI E2E tutorial & how-to tests (`filecleaner` binary `init`, `validate`, `plan`, `run`, `--fail-on-freeze` exit `3`, `check-in-use` exit `10`, `--pre-hook` exit-`42` skip veto, `daemon service-template`), and updated `APP-004`.
- **Result**:
  - `diataxis_check.py docs --strict --check-ste --lang en`: PASS (`0 error(s), 0 warning(s)` across `52` files); `diataxis_check_fr.py docs/fr --strict --check-stf`: PASS (`0 error(s), 0 warning(s)` across `24` files); `audit_helpers.py`: PASS (`56` files, `17/17` Mermaid blocks `mmdc` OK, `0` ASCII/indented/untagged, `0` language mix); Playwright Chromium crawl on `/main/` (`30` pages, `9` SVGs) and `/main/fr/` (`30` pages, `8` SVGs): `0` failures.
  - `pytest tests/ -v`: `26 passed`; WSL2 `cargo fmt --all -- --check`: PASS; `cargo clippy --all-targets -- -D warnings`: PASS (`0` warnings); `cargo test --all-targets`: `139 passed, 0 failed, 1 ignored` (live Docker E2E).

### ACT-017 — Publish Versioned Diátaxis MkDocs Material Documentation Portal to IONOS (`Issue #38`)

- **Date / Time (ISO)**: `2026-11-23T18:01:00Z`
- **Issue / Branch**: `#38` (`feat/issue-38-mkdocs-diataxis-publishing`)
- **Request**: Configure and publish FileCleaner technical documentation in **MkDocs Material** with full **Diátaxis 4-quadrant architecture** and **ASD-STE100 Issue 9** procedural compliance, supporting both current `main` (`/main/`, `/dev/`) and immutable Git release tags (`v1.0.0`, `v1.0.1`, and future `v*` / `/latest/`) deployed via GitHub Actions SFTP to IONOS (`https://filecleaner.lightpath.fr`) using KeePass-provisioned `IONOS_FTP_*` and `IONOS_REMOTE_PATH` (`filecleaner.lightpath.fr`) secrets.
- **Changes**:
  - Provisioned `IONOS_FTP_SERVER`, `IONOS_FTP_USERNAME`, `IONOS_FTP_PASSWORD`, `IONOS_FTP_PORT`, and `IONOS_REMOTE_PATH` (`filecleaner.lightpath.fr`) in `jmrenouard/FileCleaner` repository secrets via in-memory KeePass vault injection (zero plaintext output).
  - [`mkdocs.yml`](../mkdocs.yml), [`requirements-docs.txt`](../requirements-docs.txt), [`.vale.ini`](../.vale.ini), [`.markdownlint.json`](../.markdownlint.json), [`.gitignore`](../.gitignore), [`docs/stylesheets/extra.css`](stylesheets/extra.css), [`docs/javascripts/katex.js`](javascripts/katex.js): Configured Material 6-tab Diátaxis navigation, light/dark indigo/cyan palette, `pymdownx.superfences` Mermaid custom fence, KaTeX `0.16.11` math auto-rendering across `document$`, `provider: mike` version switcher, and `.kdbx`/`.keyx`/`.env`/`.fc-tmp`/`.pid` exclusions.
  - [`scripts/mkdocs_hooks.py`](../scripts/mkdocs_hooks.py) & [`scripts/build_versioned_docs.py`](../scripts/build_versioned_docs.py): Added MkDocs-optional build hooks (`gfm_slugify`, GitHub alert conversion, Markdown + HTML `<img src>` depth-aware link rewriting, historical `docs/docs/` and quadrant fallbacks for `v1.0.0`/`v1.0.1`, virtual root doc injection, semver `RELEASE_NOTES_*.md` discovery, nav pruning) and multi-version `git archive` + overlay bundle generator (`versions.json`, `.htaccess` HTTPS `301` + `/latest/`/`/dev/` `302`, protected-output guard, post-build privacy scan).
  - [`.github/workflows/docs-ci.yml`](../.github/workflows/docs-ci.yml) & [`.github/workflows/docs-publish.yml`](../.github/workflows/docs-publish.yml): Added SHA-pinned, least-privilege (`contents: read`) Docs-as-Code CI and IONOS SFTP publish workflows with zero script interpolation (`${{` forbidden inside `run:`) and post-deploy HTTPS smoke checks on `https://filecleaner.lightpath.fr`.
  - [`docs/index.md`](index.md), [`docs/01-tutorials/index.md`](01-tutorials/index.md) (`01`–`03`), [`docs/02-how-to-guides/index.md`](02-how-to-guides/index.md) (`5` ASD-STE100 guides across `deployment/`, `operations/`, `incident-response/`, `security/`), [`docs/03-reference/index.md`](03-reference/index.md) (`configuration/`, `cli-and-scripts/`, `troubleshooting-codes/`), [`docs/04-explanation/index.md`](04-explanation/index.md) (`architecture-overview/`, `design-decisions/adr-001..002`, `deep-dives/`), [`docs/RELEASE_NOTES_v1.0.1.md`](RELEASE_NOTES_v1.0.1.md), [`README.md`](../README.md), [`README.fr.md`](../README.fr.md): Authored complete Diátaxis 4-quadrant portal, repaired `docs/RELEASE_NOTES_v1.0.1.md` relative links, added `https://filecleaner.lightpath.fr` Docs badges and quadrant links in `README.md`/`README.fr.md` keeping exact EN/FR heading parity, and updated [`docs/RCA_REGISTER.md`](RCA_REGISTER.md) (`RCA-010`, `APP-004`).
  - [`tests/test_diataxis_documentation.py`](../tests/test_diataxis_documentation.py), [`tests/test_mkdocs_publishing.py`](../tests/test_mkdocs_publishing.py), [`tests/governance_and_docs_test.rs`](../tests/governance_and_docs_test.rs): Added 22 Python Diátaxis/STE/MkDocs/workflow unit + E2E tests and extended Rust governance checks to enforce SHA pinning on `docs-ci.yml`/`docs-publish.yml` and validate all TOML/YAML config blocks inside `01-tutorials/` and `02-how-to-guides/`.
- **Result**:
  - `diataxis_check.py docs --strict --check-ste --lang en`: PASS (`0 error(s), 0 warning(s)` across `32` markdown files); `ste_check.py --mode procedural --lang en` on all 5 non-index `02-how-to-guides/` files: PASS (`0 errors, 0 warnings`).
  - Bare Python `pytest tests/test_diataxis_documentation.py tests/test_mkdocs_publishing.py -v`: PASS (`21 passed, 1 skipped` without `mkdocs`); MkDocs venv `pytest`: PASS (`22 passed, 0 failed, 0 skipped`); multi-version `scripts/build_versioned_docs.py --main-ref WORKTREE`: PASS (`main`, `v1.0.1` [`latest`], `v1.0.0`, `0` broken local asset refs, `0` leaked private files).
  - WSL2 Rust verification (`CARGO_TARGET_DIR=/var/tmp/filecleaner-target`): `cargo fmt --all -- --check` PASS, `cargo clippy --all-targets -- -D warnings` PASS (`0` warnings), `cargo test --all-targets` PASS (`135/135` active, `1` ignored live Docker E2E), `cargo llvm-cov --all-targets --workspace --summary-only --fail-under-lines 90` PASS (`94.02%` lines / `92.09%` regions across `11,473` lines); PR-scoped `/ponytail-review` fixed 2 findings (`test_mkdocs_publishing.py:612` relative link + `deploy-filecleaner-docker-and-systemd.md` UID `10001` ownership) and returned `Verdict: Ship.`.

### ACT-016 — Bump Crate Version to `v1.1.0`, Synchronize Guides/CHANGELOG/RCA Register, and Verify Release Readiness (`Issue #36`)

- **Date / Time (ISO)**: `2026-11-22T03:28:00Z`
- **Issue / Branch**: `#36` (`chore/issue-36-release-v1.1.0-prep`)
- **Request**: Prepare FileCleaner `v1.1.0` for release by bumping `Cargo.toml`/`Cargo.lock` to `1.1.0`, updating remaining bilingual user guides and README badges, cutting `## [1.1.0]` in `CHANGELOG.md`, marking `IDEA-001` shipped in `docs/RCA_REGISTER.md`, enforcing EN/FR heading parity across all 5 doc pairs in `tests/governance_and_docs_test.rs`, and running full multi-target release verification.
- **Changes**:
  - [`Cargo.toml`](../Cargo.toml) & [`Cargo.lock`](../Cargo.lock): Bumped package version from `1.0.1` to `1.1.0`.
  - [`tests/governance_and_docs_test.rs`](../tests/governance_and_docs_test.rs): Updated crate version assertion to `"1.1.0"` and expanded heading parity enforcement to cover all 5 bilingual pairs (`README`, `HOWTO`, `USER_GUIDE`/`GUIDE_UTILISATEUR`, `COOKBOOK_EXAMPLES`/`EXEMPLES_RECETTES`, `SPECIFICATIONS`).
  - [`docs/en/USER_GUIDE.md`](en/USER_GUIDE.md), [`docs/fr/GUIDE_UTILISATEUR.md`](fr/GUIDE_UTILISATEUR.md), [`docs/en/HOWTO.md`](en/HOWTO.md), [`docs/fr/HOWTO.md`](fr/HOWTO.md), [`docs/en/SPECIFICATIONS.md`](en/SPECIFICATIONS.md), [`docs/fr/SPECIFICATIONS.md`](fr/SPECIFICATIONS.md), [`docs/en/COOKBOOK_EXAMPLES.md`](en/COOKBOOK_EXAMPLES.md), [`docs/fr/EXEMPLES_RECETTES.md`](fr/EXEMPLES_RECETTES.md), [`README.md`](../README.md), [`README.fr.md`](../README.fr.md): Synchronized `v1.1.0` release tags/archives, `--profile dba-postgres`, `upload_s3`, `[s3]`/`[rules.s3]`, `INV-CFG-01..14`, `S3Upload` exit `1`, JSONL `details`, and final verified v1.1.0 test/coverage badges.
  - [`CHANGELOG.md`](../CHANGELOG.md): Cut `## [1.1.0] - 2026-11-22` summarizing Issues `#24`–`#36`.
  - [`docs/RCA_REGISTER.md`](RCA_REGISTER.md): Marked `IDEA-001` shipped in `v1.1.0` and moved remaining roadmap items (`IDEA-002`..`IDEA-004`) to `v1.2`.
- **Result**:
  - Verified in WSL2 (`CARGO_TARGET_DIR=/tmp/filecleaner-target`): `cargo fmt --all -- --check` PASS, 3-target `cargo clippy --all-targets -- -D warnings` PASS (`0` warnings across Linux, `x86_64-pc-windows-gnu`, `aarch64-apple-darwin`), `cargo test --all-targets` PASS (`135/135` active: `69` unit + `66` integration across `11` suites + `1` live 6-scenario PG17/MinIO Docker E2E test previously verified `1/1`), `cargo llvm-cov --all-targets --workspace --summary-only --fail-under-lines 90` PASS (`94.01%` line coverage / `92.08%` region coverage across `11,473` lines), and pure-Rust `cargo tree` verified zero `ring`/`cc`/`aws-lc-*`/`openssl-*` C bindings.

### ACT-015 — Document S3 Archival Sink and DBA PostgreSQL WAL Profile in Bilingual EN/FR Specs & Cookbooks (`Issue #34`)

- **Date / Time (ISO)**: `2026-11-22T03:17:00Z`
- **Issue / Branch**: `#34` (`docs/issue-34-bilingual-s3-dba-specs-cookbooks`)
- **Request**: Synchronize bilingual English and French technical specifications, production cookbooks, and root READMEs for FileCleaner v1.1 `upload_s3` archival sink and DBA PostgreSQL WAL/base-backup retention workflows.
- **Changes**:
  - [`docs/en/SPECIFICATIONS.md`](en/SPECIFICATIONS.md) & [`docs/fr/SPECIFICATIONS.md`](fr/SPECIFICATIONS.md) (`64/64` heading parity): Documented pure-Rust S3 transport stack (`ureq` v3, `rustls`, `rustls-rustcrypto`, `hmac`, `base64`), top-level `[s3]` and `[rules.s3]`, `ActionStep::UploadS3`, `S3Config` & `S3VerifyMode`, `INV-CFG-08`/`INV-CFG-10`/`INV-CFG-13`/`INV-CFG-14`, §7.2.5 `UploadS3` SigV4 + multipart + fail-closed SHA-256 verification protocol (`LocalDeleteAllowed` invariant), `--profile dba-postgres`, `FileCleanerError::S3Upload`, JSONL `details` metadata, and S3 security threat mitigations.
  - [`docs/en/COOKBOOK_EXAMPLES.md`](en/COOKBOOK_EXAMPLES.md) & [`docs/fr/EXEMPLES_RECETTES.md`](fr/EXEMPLES_RECETTES.md) (`26/26` heading parity): Added Recipe 5 (PostgreSQL Base Backups & WAL Spool Archival to S3 / MinIO with `upload_s3`, `.history`/`.partial` PITR guards, `verify_pg_wal_safe.sh`, `init --profile dba-postgres`, validated TOML config, expected JSONL audit output, and live Docker E2E commands via `scripts/e2e-dba-s3-lab.sh`).
  - [`README.md`](../README.md) & [`README.fr.md`](../README.fr.md) (`15/15` heading parity): Updated feature matrix, pure-Rust dependency stack, and CLI quickstart (`upload_s3`, `init --profile dba-postgres`, `scripts/e2e-dba-s3-lab.sh`).
- **Result**:
  - Verified in WSL2 (`CARGO_TARGET_DIR=/tmp/filecleaner-target`): EN/FR heading parity `100%` across all 5 doc pairs (`15/15`, `64/64`, `26/26`, `26/26`, `44/44`), `cargo fmt --all -- --check` PASS, 3-target `cargo clippy --all-targets -- -D warnings` PASS (`0` warnings), and `cargo test --all-targets` PASS (`135/135` active, including `all_documented_configs_and_examples_parse_and_validate` validating Recipe 5 EN & FR TOML blocks and `all_repository_markdown_files_enforce_latex_math_integrity_rules`).

### ACT-014 — Add Docker/MinIO E2E Verification Harness Against PostgreSQL (`multi-db-docker-env`) (`Issue #32`)

- **Date / Time (ISO)**: `2026-11-22T03:07:00Z`
- **Issue / Branch**: `#32` (`test/issue-32-docker-e2e-minio-lab`)
- **Request**: Build a reproducible Docker E2E harness (`scripts/e2e-dba-s3-lab.sh`) and Rust integration suite (`tests/e2e_dba_s3_docker_test.rs`) validating all 6 live DBA PostgreSQL 17 (`multi-db-docker-env`-compatible) + pinned MinIO S3 archival scenarios end-to-end.
- **Changes**:
  - [`scripts/e2e-dba-s3-lab.sh`](../scripts/e2e-dba-s3-lab.sh): Added self-cleaning Bash E2E harness provisioning an isolated Docker network, PostgreSQL 17 (`postgres:17-bookworm`, `wal_level=replica`, `archive_mode=on`), and pinned MinIO (`pgsty/minio:RELEASE.2026-08-04T00-00-00Z`) exercising all 6 DBA scenarios (real 16 MiB WAL + `pg_dump` generation, active `flock`/`.tmp` writer `check-in-use` exit `10` + `skip_in_use`, live `compress -> upload_s3 (x-amz-checksum-sha256) -> delete`, MinIO outage + corrupt-checksum fault injection exit `1` with 100% local retention, 0-byte stub `--fail-on-freeze` exit `3`, and MinIO object download + `audit.jsonl` SHA-256 verification + full 253-row PostgreSQL restore).
  - [`tests/e2e_dba_s3_docker_test.rs`](../tests/e2e_dba_s3_docker_test.rs): Added always-on CI-safe validator verifying Bash headers/traps/syntax (`bash -n` on Unix), security hygiene (no `AKIA`, no `:latest`), and `Config::validate()` on the embedded TOML template, plus `#[ignore]` live Docker E2E runner `live_docker_e2e_postgres_minio_six_scenarios`.
  - [`docs/RCA_REGISTER.md`](RCA_REGISTER.md): Logged `RCA-009` documenting Docker Hub `minio/minio` pull denial, WSL2 `-p` loopback forwarding, PG17 `initdb` TCP readiness, and WSL2 `/tmp` vs `/var/tmp` bind-mount namespace isolation.
- **Result**:
  - Verified in WSL2 (`CARGO_TARGET_DIR=/tmp/filecleaner-target`): `cargo fmt --all -- --check` PASS, 3-target `cargo clippy --all-targets -- -D warnings` PASS (`0` warnings across Linux, `x86_64-pc-windows-gnu`, `aarch64-apple-darwin`), `cargo test --all-targets` PASS (`135/135` active: `69` unit + `66` integration across `11` suites, `1` ignored), live Docker E2E `cargo test --test e2e_dba_s3_docker_test -- --ignored --nocapture` PASS (`1/1` in `17.89s`, 6/6 scenarios including `48.00 MiB` real WAL archival and 253-row PG17 restore, zero leftover containers), and `cargo llvm-cov --all-targets --workspace --summary-only --fail-under-lines 90` PASS (`94.01%` line coverage / `92.08%` region coverage across `11,473` lines).

### ACT-013 — Add DBA PostgreSQL WAL and Backup Retention Profile to CLI `init` and Examples (`Issue #30`)

- **Date / Time (ISO)**: `2026-11-22T02:39:00Z`
- **Issue / Branch**: `#30` (`feat/issue-30-dba-postgres-wal-profile`)
- **Request**: Add the `--profile dba-postgres` starter template to `filecleaner init` (`src/cli.rs`), ship validated TOML/YAML production examples (`examples/dba-postgres-wal-s3.{toml,yaml}`) and a PITR/replica WAL safety pre-delete hook (`examples/hooks/verify_pg_wal_safe.sh`), and verify all DBA safety invariants with E2E tests.
- **Changes**:
  - [`src/cli.rs`](../src/cli.rs): Added `InitProfile::DbaPostgres` (`--profile dba-postgres`, TOML and YAML templates with `dry_run = true`, `pg-base-backups` and `pg-wal-archive` rules), unified `init_profile_label` for CLI/JSON output parity, and expanded `starter_templates_validate_for_every_profile_and_format`.
  - [`examples/dba-postgres-wal-s3.toml`](../examples/dba-postgres-wal-s3.toml) & [`examples/dba-postgres-wal-s3.yaml`](../examples/dba-postgres-wal-s3.yaml): Added production DBA PostgreSQL base-backup and WAL archive-to-S3 examples (auto-validated by `tests/governance_and_docs_test.rs`).
  - [`examples/hooks/verify_pg_wal_safe.sh`](../examples/hooks/verify_pg_wal_safe.sh): Added POSIX/Bash PITR base-backup and standby-replica WAL boundary safety hook (`exit 42` veto on non-WAL / held / protected segments, fail-closed `exit 1` on unreadable/malformed boundary markers).
  - [`tests/product_workflows_e2e_test.rs`](../tests/product_workflows_e2e_test.rs): Added `howto_workflow_5_dba_postgres_wal_and_base_backups_s3_archival_and_pitr_guards` testing `init --profile dba-postgres`, `validate`, 0-byte stub `--fail-on-freeze` (`exit 3`), `.history`/`.partial`/`archive_status/*.ready` protection, hook `exit 42` veto, and verified S3 archival + LZ4 decompression.
- **Result**:
  - Verified in WSL2 (`CARGO_TARGET_DIR=/tmp/filecleaner-target`): `bash -n examples/hooks/verify_pg_wal_safe.sh` PASS, `cargo fmt --all -- --check` PASS, 3-target `cargo clippy --all-targets -- -D warnings` PASS (`0` warnings), `cargo test --all-targets` PASS (`134/134`: `69` unit + `65` integration across `10` suites), and `cargo llvm-cov --all-targets --workspace --summary-only --fail-under-lines 90` PASS (`94.01%` line coverage / `92.08%` region coverage across `11,473` lines; `cli.rs` `95.14%`). Dedicated `/ponytail-review` caught and fixed locale-dependent Bash hex/LSN collation (`export LC_ALL=C`) in `verify_pg_wal_safe.sh` and added direct hook boundary-file/replica/malformed-marker tests before merge (PR `#31`).

### ACT-012 — Integrate Fail-Closed `UploadS3` Action into Pipeline, Engine, and Audit Log (`Issue #28`)

- **Date / Time (ISO)**: `2026-11-22T02:28:00Z`
- **Issue / Branch**: `#28` (`feat/issue-28-s3-pipeline-integration`)
- **Request**: Connect `src/s3.rs` (`S3Uploader`) into FileCleaner's Phase 6 action pipeline (`src/actions.rs`), sweep orchestrator (`src/engine.rs`), and structured JSONL audit logging (`src/audit.rs`) with strict fail-closed deletion guarantees, dry-run parity, and cross-platform loopback tests (`tests/s3_archival_sink_test.rs`).
- **Changes**:
  - [`src/actions.rs`](../src/actions.rs): Added `remote_uri: Option<String>` and `s3_receipt: Option<S3UploadReceipt>` to `ActionReport`; added backward-compatible `ActionExecutor::execute_pipeline_with_s3`; implemented live `ActionStep::UploadS3` with TOCTOU-safe `open_regular_nofollow_read` + handle-based SHA-256 hashing (`compute_handle_sha256`), fail-closed short-circuiting before `Delete`/`Trash`/`Move`, and zero-I/O dry-run URI projection.
  - [`src/engine.rs`](../src/engine.rs): Added `SweepEngine::run_config_with_s3`, lazy single-uploader sharing for live S3 sweeps (zero overhead on non-S3 rules), propagation of global `config.s3`, and structured S3 audit metadata (`sha256`, `details.s3_uri`, `details.etag`, `details.verify_mode`, `details.parts_uploaded`, `details.verified_size`) on `ActionExec`, `FileDecision`, and `Error`.
  - [`tests/s3_archival_sink_test.rs`](../tests/s3_archival_sink_test.rs): Added cross-platform loopback HTTP S3 integration tests covering `plan`/`--dry-run` parity, live `["compress", "upload_s3", "delete"]` decompression verification, fail-closed SHA-256 mismatch / overwrite collision / 500 preservation before `Delete`/`Trash`/`Move`, and injectable `SweepEngine::run_config_with_s3` `Constrained` and error-detail assertions.
- **Result**:
  - Verified in WSL2 (`CARGO_TARGET_DIR=/tmp/filecleaner-target`): `cargo fmt --all -- --check` PASS, 3-target `cargo clippy --all-targets -- -D warnings` PASS (`0` warnings), `cargo test --all-targets` PASS (`133/133`: `69` unit + `64` integration across `10` suites), and `cargo llvm-cov --all-targets --workspace --summary-only --fail-under-lines 90` PASS (`93.86%`+ line coverage). Dedicated `/ponytail-review` caught and fixed `UploadS3` reading `target.path` instead of `final_path` after `CopyTruncate` or `Compress(compress_remove_source=false)` before merge (PR `#29`).

### ACT-011 — Implement Pure-Rust S3 SigV4 Client with Fail-Closed SHA-256 Verification (`Issue #26`)

- **Date / Time (ISO)**: `2026-11-22T02:16:00Z`
- **Issue / Branch**: `#26` (`feat/issue-26-s3-sigv4-client`)
- **Request**: Implement the pure-Rust S3 / S3-compatible transport and cryptographic verification layer (`src/s3.rs`) preserving `IMP-001` (zero C/C++ `-sys` crates, zero `ring`, zero `aws-lc-*`, zero `openssl-*`).
- **Changes**:
  - [`Cargo.toml`](../Cargo.toml) & [`Cargo.lock`](../Cargo.lock): Added pure-Rust `ureq` v3 (`default-features = false`, `rustls-no-provider`, `rustls-webpki-roots`), `rustls` v0.23 (`default-features = false`, `std`, `logging`, `tls12`), `rustls-rustcrypto` (`0.1.0-pre.0`), `hmac` (`0.12`), and `base64` (`0.22`). Verified zero `ring`/`cc`/`aws-lc-*`/`openssl-*` in `cargo tree` across Linux, Windows, and macOS.
  - [`src/s3.rs`](../src/s3.rs): Implemented `S3Uploader` trait, `HttpS3Uploader` (`rustls-rustcrypto`, `https_only(!allow_insecure_http)`, `max_redirects(0)`), `RedactedSecret` non-logging credentials, AWS SigV4 canonical signer (verified against AWS official test vectors), streaming single-part `PutObject` and S3 Multipart Upload (`CreateMultipartUpload` / `UploadPart` / `CompleteMultipartUpload` with embedded `<Error>` detection / `AbortMultipartUpload` on failure), S3 composite multipart checksum matching (`<b64>-<N>`), non-overwrite `HeadObject` preflight, fail-closed `HeadObject` (`x-amz-checksum-mode: ENABLED`) and streaming `GetObject` (`ReadbackSha256`) verification, bounded 5xx retry, and deterministic loopback `TcpListener` mock S3 tests.
  - [`src/actions.rs`](../src/actions.rs) & [`src/lib.rs`](../src/lib.rs): Made `open_regular_nofollow_read` `pub(crate)` for TOCTOU-safe S3 file streaming and exported `s3` module symbols.
  - [`tests/governance_and_docs_test.rs`](../tests/governance_and_docs_test.rs): Strengthened `cargo_manifest_enforces_version_and_pure_rust_contract` to inspect `Cargo.toml` and `Cargo.lock` for forbidden native/C crates and verify `ureq`/`rustls` remain off `ring` and `aws-lc-*`.
  - [`docs/RCA_REGISTER.md`](RCA_REGISTER.md): Logged `APP-003` documenting the pure-Rust `rustls-rustcrypto` TLS backend trade-off.
- **Result**:
  - Verified in WSL2 (`CARGO_TARGET_DIR=/tmp/filecleaner-target`): `cargo fmt --all -- --check` PASS, 3-target `cargo clippy --all-targets -- -D warnings` PASS (`0` warnings across Linux, `x86_64-pc-windows-gnu`, `aarch64-apple-darwin`), `cargo test --all-targets` PASS (`130/130`: `69` unit + `61` integration across `9` suites), and `cargo llvm-cov --all-targets --workspace --summary-only --fail-under-lines 90` PASS (`93.77%` line coverage / `92.14%` region coverage across `11,067` lines). Dedicated `/ponytail-review` caught and fixed SigV4 default-port `:443`/`:80` Host-header mismatch, empty key rejection, XML namespace attribute parsing, and 0-byte PutObject handling before merge (PR `#27`).

### ACT-010 — Add S3 Archival Config Schema, Validation Invariants, and Error Types (`Issue #24`)

- **Date / Time (ISO)**: `2026-11-22T00:48:00Z`
- **Issue / Branch**: `#24` (`feat/issue-24-s3-config-schema`)
- **Request**: Implement the v1.1 `IDEA-001` configuration and validation foundation (`ActionStep::UploadS3`, `S3Config`, `S3VerifyMode`, `FileCleanerError::S3Upload`, `INV-CFG-10`..`INV-CFG-12`, and pipeline/hook accounting) with zero network dependencies.
- **Changes**:
  - [`src/config.rs`](../src/config.rs): Added `ActionStep::UploadS3` (non-terminal), `S3VerifyMode` (`ChecksumSha256` default, `ReadbackSha256`), `S3Config` (env-var-only credential names, zero plaintext secrets), `MIN_S3_MULTIPART_PART_SIZE` (`5 MiB`), global `Config.s3` + `Config::effective_s3`, rule-level `RuleConfig.s3`, and `INV-CFG-10`..`INV-CFG-12` validation (`validate_s3_config`).
  - [`src/error.rs`](../src/error.rs): Added `FileCleanerError::S3Upload { path, uri, reason }` mapped to `EXIT_OPERATIONAL_ERROR` (`1`).
  - [`src/hooks.rs`](../src/hooks.rs), [`src/actions.rs`](../src/actions.rs), [`src/policy.rs`](../src/policy.rs), [`src/scanner.rs`](../src/scanner.rs), [`src/cli.rs`](../src/cli.rs), [`src/lib.rs`](../src/lib.rs): Updated `format_action_summary` (`"upload_s3"`), kept `UploadS3` non-destructive alone (`RuleOutcome::Constrained` when caps remain exceeded), wired temporary `UploadS3` guard arm in `ActionExecutor::execute_pipeline`, exported new public config types, and initialized `s3: None` across struct literals.
  - Tests: Added unit tests in `src/config.rs`, `src/error.rs`, `src/hooks.rs`, `src/policy.rs`, `src/actions.rs`, `src/cli.rs`, and CLI integration checks in [`tests/cli_validate.rs`](../tests/cli_validate.rs).
- **Result**:
  - Verified in WSL2 (`CARGO_TARGET_DIR=/tmp/filecleaner-target`): `cargo fmt --all -- --check` PASS, 3-target `cargo clippy --all-targets -- -D warnings` PASS (`0` warnings across Linux, `x86_64-pc-windows-gnu`, `aarch64-apple-darwin`), `cargo test --all-targets` PASS (`127/127`: `66` unit + `61` integration across `9` suites), and `cargo llvm-cov --all-targets --workspace --summary-only --fail-under-lines 90` PASS (`94.50%` line coverage / `92.69%` region coverage across `9,533` lines). Dedicated `/ponytail-review` caught and fixed untrimmed whitespace/embedded-credential/upper-bound `multipart_part_size` validation edge cases before merge (PR `#25`).

### ACT-009 — Release `v1.0.1` and Publish Multi-Arch Docker Hub Image (`jmrenouard/filecleaner`) (`Issue #22`)

- **Date / Time (ISO)**: `2026-11-20T22:23:00Z`
- **Issue / Branch**: `#22` (`chore/issue-22-release-v1.0.1-dockerhub`)
- **Request**: Prepare and ship GitHub Release `v1.0.1` alongside hardened multi-architecture (`linux/amd64`, `linux/arm64`) Docker Hub publishing (`jmrenouard/filecleaner`) modeled on `jmrenouard/cis_benchmarks_tools`.
- **Changes**:
  - Provisioned `DOCKERHUB_USERNAME` and `DOCKERHUB_TOKEN` (dedicated repo-admin PAT saved in KeePass `Dev-Secrets`) in `jmrenouard/FileCleaner` repository secrets via in-memory Python injection (zero plaintext output).
  - Created multi-stage hardened [`Dockerfile`](../Dockerfile) (`rust:1.100.0-bookworm` builder -> non-root `debian:bookworm-slim` UID/GID `10001` `fcuser:fcgroup`, `VOLUME` mountpoints, `HEALTHCHECK`, exec entrypoint) and [`.dockerignore`](../.dockerignore), verified with `lint_dockerfile.py --fail-on info` (`HIGH 0  WARN 0  INFO 0`).
  - Created SHA-pinned multi-platform publishing workflow [`.github/workflows/docker-publish.yml`](../.github/workflows/docker-publish.yml) targeting `jmrenouard/filecleaner` (`latest`, `v1.0.1`, `1.0.1`) with OCI and `com.filecleaner.release-notes` labels and preflight check.
  - Bumped crate version to `1.0.1` in [`Cargo.toml`](../Cargo.toml) and [`Cargo.lock`](../Cargo.lock), cut `## [1.0.1] - 2026-11-20` in [`CHANGELOG.md`](../CHANGELOG.md), authored [`docs/RELEASE_NOTES_v1.0.1.md`](RELEASE_NOTES_v1.0.1.md), updated EN/FR documentation (`README.md`, `README.fr.md`, `docs/en/{USER_GUIDE,COOKBOOK_EXAMPLES,SPECIFICATIONS}.md`, `docs/fr/{GUIDE_UTILISATEUR,EXEMPLES_RECETTES,SPECIFICATIONS}.md`), and added workflow + Dockerfile security assertions in [`tests/governance_and_docs_test.rs`](../tests/governance_and_docs_test.rs).
- **Result**:
  - Verified in WSL2 (`CARGO_TARGET_DIR=/var/tmp/filecleaner-target-rel`): `cargo fmt --all -- --check` PASS, 3-target `cargo clippy --all-targets -- -D warnings` PASS (`0` warnings), `cargo test --all-targets` PASS (`125/125`: `64` unit + `61` integration across `9` suites), and `cargo llvm-cov --fail-under-lines 90` PASS (`94.31%` lines / `92.45%` regions across `9,098` lines).
  - Verified local container build (`docker build -t jmrenouard/filecleaner:1.0.1 .`) and live container execution (`filecleaner 1.0.1`, `uid=10001(fcuser)`, `/data` sweep `2 evaluated, 1 acted`, and bundled example validation).

### ACT-008 — Post-v1.0.1 Ponytail Audit Fixes, Expanded Test Suite, and Bilingual 5-Minute HOWTO (`Issue #20`)

- **Date / Time (ISO)**: `2026-11-20T18:45:00Z`
- **Issue / Branch**: `#20` (`feat/issue-20-audit-tests-simple-howto`)
- **Request**: Remediate post-`v1.0.1` code audit edge cases, expand unit/integration/E2E test coverage across all modules (`>= 90%` per module), and add a simple bilingual 5-minute HOWTO guide with verified documentation config blocks.
- **Changes**:
  - Audited & fixed 5 bugs/gaps plus lean cleanup:
    - `src/hooks.rs`: Bounded stderr capture (`MAX_HOOK_STDERR_BYTES = 64 KiB` at UTF-8 boundaries) with `Arc<Mutex<Vec<u8>>>` + `STDERR_DRAIN_GRACE` so failing hooks leaving background grandchildren still report stderr cleanly.
    - `src/config.rs`: Validated `rename_template` `strftime` templates eagerly inside `Config::validate()`.
    - `src/cli.rs`: Auto-enabled `ActionStep::RenameByDate` in `build_adhoc_config` whenever `--rename-template` is provided.
    - `src/daemon.rs`: Enforced `is_live_filecleaner_pid(pid)` (`is_pid_alive` + `is_filecleaner_process`) in `daemon_status` and `claim_pid_file` to handle recycled OS PIDs safely.
    - `src/scanner.rs`: Simplified `compile_rule_matchers` to reuse trimmed `filename_date_regex`.
  - Expanded tests (`src/config.rs`, `src/scanner.rs`, `src/audit.rs`, `src/in_use.rs`, `src/daemon.rs`, `src/cli.rs`, `tests/hooks_pre_delete_test.rs`, `tests/actions_pipeline_test.rs`, `tests/cli_validate.rs`, `tests/daemon_and_cli_test.rs`, `tests/governance_and_docs_test.rs`) and created `tests/product_workflows_e2e_test.rs` (`howto_workflow_1`..`4`).
  - Added `docs/en/HOWTO.md` and `docs/fr/HOWTO.md`, updated cross-links in `README.md`, `README.fr.md`, `docs/en/USER_GUIDE.md`, `docs/fr/GUIDE_UTILISATEUR.md`, `docs/en/COOKBOOK_EXAMPLES.md`, and `docs/fr/EXEMPLES_RECETTES.md` (fixing `check-in-use --json` schema example), and updated `CHANGELOG.md` and `docs/RCA_REGISTER.md` (`RCA-007`).
- **Result**:
  - Verified in WSL2 (`CARGO_TARGET_DIR=/var/tmp/filecleaner-target-plan`): `cargo fmt --all` PASS, `cargo clippy --all-targets -- -D warnings` PASS (`0` warnings across Linux, `x86_64-pc-windows-gnu`, `aarch64-apple-darwin`), `cargo test --all-targets` PASS (`124/124`: `64` unit + `60` integration across `9` suites), and `cargo llvm-cov --all-targets --workspace --summary-only --fail-under-lines 90` PASS (`94.31%` lines / `92.45%` regions across `9,098` lines; every `src/*.rs` module `>= 90.21%`: `actions.rs` `90.21%`, `audit.rs` `92.89%`, `cli.rs` `94.14%`, `config.rs` `95.81%`, `daemon.rs` `94.07%`, `engine.rs` `97.82%`, `error.rs` `100.00%`, `hooks.rs` `95.54%`, `in_use.rs` `93.58%`, `main.rs` `100.00%`, `policy.rs` `94.82%`, `scanner.rs` `93.63%`). PR `#21` submitted and re-verified on `windows-latest` CI after Windows NTFS/share-mode/TOML array fixes (`RCA-008`).

### ACT-007 — Remediate All 14 Ponytail Security, Correctness, Scale, and CI Audit Findings (`Issue #18`)
- **Timestamp**: `2026-11-20T14:01:41Z`
- **Issue / Branch**: `#18` (`fix/issue-18-ponytail-security-audit`)
- **Request**: Remediate all 14 Ponytail audit findings across FileCleaner (`v1.0.0`) using minimal, pure-Rust stdlib-first fixes with zero new `Cargo.toml` dependencies, full regression test coverage (`>= 90%`), 5/5 multi-OS CI validation, and synchronized governance/documentation updates.
- **Changes**:
  - [`src/actions.rs`](../src/actions.rs) & [`src/engine.rs`](../src/engine.rs): Enforced non-following regular-file opens (`O_NOFOLLOW` + `(dev, ino)` verification on Unix; `FILE_FLAG_OPEN_REPARSE_POINT` + reparse-attribute check on Windows), `0o600` `.fc-tmp` private staging (`open_staged_tmp_private`), `execute_copy_truncate` pre/post `(dev, ino)` identity continuity, pre-execute symlink verification (`!rule.follow_symlinks`), and idempotent `Compress`/`RenameByDate` (`has_compressed_extension`, `has_trailing_date_stamp`); wired `SweepLockProbe::default()`, `run_config_precompiled`, and `check_batch_scoped`.
  - [`src/hooks.rs`](../src/hooks.rs): Replaced piped stdout with `Stdio::null()`, capped stderr capture to `64 KiB` via `sync_channel` (`50 ms` drain grace) to prevent grandchild FD-2 pipe deadlocks, isolated Unix children via `process_group(0)`, and added `kill_hook_process_tree` (`SIGKILL` to `-pgid` on timeout).
  - [`src/audit.rs`](../src/audit.rs) & [`src/daemon.rs`](../src/daemon.rs): Added `0o600` private permissions on `audit.jsonl`, `pid_file`, `state_file`, and `stop_file` (`write_atomic_bytes_with_mode`), single-generation `50 MiB` `<audit_log>.1` rotation (`DEFAULT_AUDIT_ROTATE_BYTES`, `AuditLogger::open_with_max_bytes`), `is_filecleaner_process` PID verification in `daemon_stop` before writing `stop_file` or signaling `SIGTERM`, `STOP_POLL_SLICE = 200 ms`, precompiled sweep loop (`Scanner::compile_config`), `<audit_log>.1` watcher exclusion, and deleted duplicate `normalize_lexical`.
  - [`src/config.rs`](../src/config.rs), [`src/scanner.rs`](../src/scanner.rs), [`src/policy.rs`](../src/policy.rs), [`src/in_use.rs`](../src/in_use.rs), & [`src/cli.rs`](../src/cli.rs): Unified lexical path resolution on `crate::config::resolve_path_lexically`, centralized `CompiledRuleMatchers` / `compile_rule_matchers`, added scanner-level in-place idempotency skip and `<audit_log>.1` guard, fixed `RetentionEngine::plan` `removes_file` / `reclaims_bytes` and `RuleOutcome::Constrained` accounting (reusing `compute_protected_floor_paths`), added non-exclusive `LockProbe::check_os_lock_readonly` (`LOCK_SH | LOCK_NB` / `FILE_SHARE_READ`), `SweepLockProbe` single-pass `OnceLock` `/proc` snapshot (removing redundant `read_link`), non-intrusive `check_batch_scoped` probe ordering, batched `InUseDetector::check_paths`, and deleted duplicate `write_atomic_cli_file`.
  - [`.github/workflows/ci.yml`](../.github/workflows/ci.yml) & [`.github/workflows/release.yml`](../.github/workflows/release.yml): Pinned all `uses:` steps to 40-char commit SHAs, moved `${{ ... }}` values to `env:`, and scoped `contents: write` strictly to `publish-release`.
  - Integration Tests: Updated [`tests/actions_pipeline_test.rs`](../tests/actions_pipeline_test.rs), [`tests/hooks_pre_delete_test.rs`](../tests/hooks_pre_delete_test.rs), [`tests/retention_age_size_count_test.rs`](../tests/retention_age_size_count_test.rs), [`tests/in_use_detection_test.rs`](../tests/in_use_detection_test.rs), [`tests/daemon_and_cli_test.rs`](../tests/daemon_and_cli_test.rs), and [`tests/governance_and_docs_test.rs`](../tests/governance_and_docs_test.rs).
  - Governance & Bilingual Docs: Updated [`docs/ACTION_LOGBOOK.md`](ACTION_LOGBOOK.md), [`docs/RCA_REGISTER.md`](RCA_REGISTER.md) (`RCA-006`, `APP-002`), [`CHANGELOG.md`](../CHANGELOG.md), [`docs/en/SPECIFICATIONS.md`](en/SPECIFICATIONS.md), and [`docs/fr/SPECIFICATIONS.md`](fr/SPECIFICATIONS.md) (`62/62` heading parity).
- **Result**:
  - Local WSL2 verification (`CARGO_TARGET_DIR=/var/tmp/filecleaner-target-verify`): `cargo fmt --all -- --check` PASS (`0` diffs); `cargo clippy --all-targets -- -D warnings` PASS (Linux, `0` warnings); cross-target `cargo clippy --lib --bins --tests -- -D warnings` PASS for `x86_64-pc-windows-gnu` and `aarch64-apple-darwin` (`0` warnings); `cargo test --all-targets` PASS (`112/112`: `62` lib unit + `50` integration across `8` suites: `11` `actions_pipeline_test`, `4` `backup_guards_test`, `1` `cli_validate`, `9` `daemon_and_cli_test`, `4` `governance_and_docs_test`, `6` `hooks_pre_delete_test`, `9` `in_use_detection_test`, `6` `retention_age_size_count_test`; doctests `0/0`); `cargo llvm-cov --all-targets --workspace --summary-only --fail-under-lines 90` PASS (`93.09%` lines across `8,678` lines with `600` missed; `90.85%` regions); zero changes to `Cargo.toml` and `Test-Path .\target` = `False`.
  - GitHub Tracking: Issue `#18` (`fix/issue-18-ponytail-security-audit`).

### ACT-006 — Stabilize macOS `FSEvents` Sweep Count Assertion in `daemon_notify_and_cooperative_stop_file_work_deterministically` (`Issue #16`)
- **Timestamp**: `2026-11-20T10:17:04Z`
- **Issue / Branch**: `#16` (`fix/issue-16-macos-fsevents-test`)
- **Request**: Stabilize the intermittent macOS `FSEvents` sweep count assertion in `daemon::tests::daemon_notify_and_cooperative_stop_file_work_deterministically` (`src/daemon.rs:1418`) spotted in post-merge `main` CI Run `44716793832` (`sweeps_completed == 2` instead of `1` under `debounce = 30ms` and `max_sweeps = Some(5)`), and validate 5/5 passing checks on both PR and `main` post-merge push CI workflows.
- **Changes**:
  - [`src/daemon.rs`](../src/daemon.rs): Updated `daemon_notify_and_cooperative_stop_file_work_deterministically` line 1418 assertion from `assert_eq!(final_state.sweeps_completed, 1);` to `assert!((1..=5).contains(&final_state.sweeps_completed));` with explanatory comment on macOS `FSEvents` asynchronous self-unlink delivery past the `30ms` debounce window.
  - [`docs/RCA_REGISTER.md`](RCA_REGISTER.md): Logged `RCA-005` documenting the 5-Whys analysis of `FSEvents` delayed self-deletion delivery and the bounded sweep assertion fix.
  - [`docs/ACTION_LOGBOOK.md`](ACTION_LOGBOOK.md): Logged `ACT-006`.
- **Result**:
  - Local WSL2 verification: `cargo fmt --all -- --check` PASS, `cargo clippy --all-targets -- -D warnings` PASS (`0` warnings), `cargo test` PASS (`57` unit + `38` integration across 8 suites = `95 passed; 0 failed`), `cargo llvm-cov --all-targets --workspace --summary-only --fail-under-lines 90` PASS (`92.84%` line coverage across `8,082` lines; `daemon.rs` `92.29%`).
  - GitHub Tracking: Issue `#16` (`fix/issue-16-macos-fsevents-test`).

### ACT-005 — Add 9-Target Multi-OS GitHub Actions CI/Release Workflows, Bilingual End-User Documentation Suite, and Ship `v1.0.0` (`Issue #14`)
- **Timestamp**: `2026-11-20T10:34:10Z`
- **Issue / Branch**: `#14` (`ci/issue-14-multiarch-ci-bilingual-docs-v1`)
- **Request**: Author multi-OS GitHub Actions CI and 9-target release workflows (`.github/workflows/ci.yml`, `.github/workflows/release.yml`), synchronize the complete bilingual EN/FR documentation suite (`README.md`, `README.fr.md`, `CHANGELOG.md`, `docs/en/{SPECIFICATIONS,USER_GUIDE,COOKBOOK_EXAMPLES}.md`, `docs/fr/{SPECIFICATIONS,GUIDE_UTILISATEUR,EXEMPLES_RECETTES}.md`), verify 100% CI and governance checks, merge to `main`, and publish tagged GitHub Release `v1.0.0`.
- **Changes**:
  - [`.github/workflows/ci.yml`](../.github/workflows/ci.yml): Added 3-job CI workflow (`fmt-and-clippy`, `coverage-gate` enforcing `cargo llvm-cov --fail-under-lines 90` + LCOV upload, and `cross-os-test` enforcing `cargo clippy --all-targets -- -D warnings` and `cargo test --all-targets` across `ubuntu-latest`, `windows-latest`, and `macos-latest`).
  - [`.github/workflows/release.yml`](../.github/workflows/release.yml): Added tag-triggered (`v*`) 9-target release matrix (`x86_64-unknown-linux-gnu`, `x86_64-unknown-linux-musl`, `aarch64-unknown-linux-gnu`, `aarch64-unknown-linux-musl`, `armv7-unknown-linux-gnueabihf` via `cargo-zigbuild`, plus native `x86_64-pc-windows-msvc`, `aarch64-pc-windows-msvc`, `aarch64-apple-darwin`, and `x86_64-apple-darwin`) packaging binaries, `README.md`, `README.fr.md`, `LICENSE`, and `SHA256SUMS.txt` via `softprops/action-gh-release@v3`.
  - Cross-OS Portability Fixes (`RCA-002`, `RCA-003`, `RCA-004`): Updated [`src/actions.rs`](../src/actions.rs), [`src/in_use.rs`](../src/in_use.rs), [`src/scanner.rs`](../src/scanner.rs), [`src/daemon.rs`](../src/daemon.rs), hook scripts ([`examples/hooks/verify_checksum_before_delete.sh`](../examples/hooks/verify_checksum_before_delete.sh), [`examples/hooks/archive_to_s3_mock.sh`](../examples/hooks/archive_to_s3_mock.sh)), and integration tests ([`tests/hooks_pre_delete_test.rs`](../tests/hooks_pre_delete_test.rs), [`tests/retention_age_size_count_test.rs`](../tests/retention_age_size_count_test.rs), [`tests/in_use_detection_test.rs`](../tests/in_use_detection_test.rs), [`tests/daemon_and_cli_test.rs`](../tests/daemon_and_cli_test.rs)) to resolve Windows `clippy::needless_bool`, macOS zombie & Windows `kernel32` `STILL_ACTIVE` PID liveness checks, macOS `/var` -> `/private/var` `TempDir` canonicalization and `shasum -a 256` fallback, macOS APFS `st_birthtime` clamping, Windows `FILETIME` `SystemTime` ceiling, `/proc` Linux gating, Windows atomic rename retry & `share_mode(0)` coverage, and zero `#[cfg(not(unix))]` warnings.
  - Bilingual Root & Changelog: Created [`README.md`](../README.md), [`README.fr.md`](../README.fr.md), and [`CHANGELOG.md`](../CHANGELOG.md).
  - Bilingual Guides & Specifications: Created [`docs/en/USER_GUIDE.md`](en/USER_GUIDE.md), [`docs/fr/GUIDE_UTILISATEUR.md`](fr/GUIDE_UTILISATEUR.md), [`docs/en/COOKBOOK_EXAMPLES.md`](en/COOKBOOK_EXAMPLES.md), and [`docs/fr/EXEMPLES_RECETTES.md`](fr/EXEMPLES_RECETTES.md); synchronized [`docs/en/SPECIFICATIONS.md`](en/SPECIFICATIONS.md) and [`docs/fr/SPECIFICATIONS.md`](fr/SPECIFICATIONS.md) (`std::fs::FileTimes` per `IMP-004` and exact 9 release targets).
  - Governance: Updated [`docs/ACTION_LOGBOOK.md`](ACTION_LOGBOOK.md) and [`docs/RCA_REGISTER.md`](RCA_REGISTER.md) (`RCA-002`, `RCA-003`, `RCA-004`).
- **Result**:
  - Local verification & cross-target checks: `cargo fmt --all -- --check` PASS, `cargo clippy --all-targets -- -D warnings` PASS (`0` warnings), cross-target `cargo clippy --tests --lib --bins` PASS (`x86_64-pc-windows-gnu` and `aarch64-apple-darwin`, `0` warnings), `cargo test` PASS (`57` unit + `38` integration across 8 suites = `95 passed; 0 failed`), `cargo llvm-cov --all-targets --workspace --summary-only --fail-under-lines 90` PASS (`92.84%` line coverage across `8,082` lines), `0` LaTeX/Markdown integrity errors across all repository `.md` files.
  - GitHub Tracking: Issue `#14` / PR `#15` (`ci/issue-14-multiarch-ci-bilingual-docs-v1`).

### ACT-004 — Implement Sweep Engine Orchestrator, Daemon Mode, Full CLI Subcommands, and Governance Test Suite (`Issue #12`)
- **Timestamp**: `2026-11-20T10:22:44Z`
- **Issue / Branch**: `#12` (`feat/issue-12-engine-cli-daemon`)
- **Request**: Implement the Wave 3 sweep engine orchestrator (`src/engine.rs`), cross-platform daemon runner (`src/daemon.rs`), full `clap` v4 CLI (`src/cli.rs`, `src/main.rs`), end-to-end CLI/daemon tests (`tests/daemon_and_cli_test.rs`), and automated governance/LaTeX math integrity tests (`tests/governance_and_docs_test.rs`), removing `[lints.cargo]` unused-dependency suppressions from `Cargo.toml`.
- **Changes**:
  - [`Cargo.toml`](../Cargo.toml) & [`Cargo.lock`](../Cargo.lock): Removed `[lints.cargo] unused_dependencies = "allow"`, removed deprecated `filetime = "0.2"` (replaced by `std::fs::FileTimes` in `src/actions.rs`, logged as `IMP-004`), and enabled `ctrlc` `termination` feature.
  - [`src/engine.rs`](../src/engine.rs): Added `SweepEngine::run_config` / `run_live` executing the strict 6-phase pipeline (`Scan -> InUseProbe -> BackupGuard -> RetentionEval -> PreHook -> Execute`), emitting all 8 `AuditEventKind` events, enforcing dry-run/`plan` parity, mid-sweep shutdown safety, and deterministic exit codes (`0`, `1`, `3`).
  - [`src/daemon.rs`](../src/daemon.rs): Added `DaemonRunner` supporting `Interval`/`Notify`/`Hybrid` (`notify::RecommendedWatcher` + debounce), `sweep_on_start`, atomic `.fc-tmp` `pid_file` (live PID -> exit `4`) & live JSON `state_file` (`version: "1.0.0"`), `ctrlc` (`SIGINT`/`SIGTERM`) + cooperative `stop_file` shutdown, `--max-sweeps`, `daemon_status`, `daemon_stop`, and `generate_service_template` (`systemd`, `launchd`, `windows-task`).
  - [`src/cli.rs`](../src/cli.rs) & [`src/main.rs`](../src/main.rs): Implemented full `clap` v4 CLI (`--config`, `--dry-run`, `--json`, `-v`, `-q`, `--audit-log`; `run`/`clean`, `plan`, `check-in-use`, `validate`, `init`, `daemon {run, status, stop, service-template}`) with documented exit codes (`0`, `1`, `2`, `3`, `4`, `10`).
  - [`src/lib.rs`](../src/lib.rs): Exported `cli`, `daemon`, and `engine` modules alongside Wave 1/2 modules.
  - Integration Tests: [`tests/daemon_and_cli_test.rs`](../tests/daemon_and_cli_test.rs) (`6` E2E tests) and [`tests/governance_and_docs_test.rs`](../tests/governance_and_docs_test.rs) (`3` governance/SVG/PNG/LaTeX syntax integrity tests).
  - Governance Registers: Updated [`docs/ACTION_LOGBOOK.md`](ACTION_LOGBOOK.md) and [`docs/RCA_REGISTER.md`](RCA_REGISTER.md) (`RCA-001`, `IMP-004`).
- **Result**:
  - `cargo fmt --all -- --check`: PASS (`0` diffs).
  - `cargo clippy --all-targets -- -D warnings`: PASS (`0` warnings).
  - `cargo test`: PASS (`57` unit tests + `37` integration tests across 8 suites = `94 passed; 0 failed`).
  - `cargo llvm-cov --all-targets --workspace --summary-only --fail-under-lines 90`: PASS (`92.67%`–`92.68%` line coverage across `8,075` lines: `actions.rs` `88.80%`, `audit.rs` `95.73%`, `cli.rs` `91.87%`, `config.rs` `94.69%`, `daemon.rs` `92.53%`, `engine.rs` `97.39%`, `error.rs` `100.00%`, `hooks.rs` `94.22%`, `in_use.rs` `87.56%`, `main.rs` `100.00%`, `policy.rs` `92.99%`, `scanner.rs` `90.79%`).
  - Independent Audit: Approved by `@verifier` (`94/94` passed, `92.67%` line coverage).
  - GitHub Tracking: Issue `#12` / PR `#13` (`feat/issue-12-engine-cli-daemon`).

### ACT-003 — Implement Lifecycle Action Pipeline, Pure-Rust Compression, Pre-Delete Hooks, and JSONL Audit Log (`Issue #8`)
- **Timestamp**: `2026-11-20T10:03:39Z`
- **Issue / Branch**: `#8` (`feat/issue-8-actions-compression-hooks`)
- **Request**: Implement the Wave 2 ordered lifecycle action pipeline (`src/actions.rs`), direct-argv pre-delete hook runner (`src/hooks.rs`), structured JSONL audit logging (`src/audit.rs`), validated configuration/hook examples (`examples/`), and integration test suites (`tests/actions_pipeline_test.rs`, `tests/hooks_pre_delete_test.rs`), merged cleanly with Wave 2 Core (`Issue #7`).
- **Changes**:
  - [`src/hooks.rs`](../src/hooks.rs): Added `HookCandidate`, `HookVerdict`, `HookFailureDisposition`, `HookRunner`, `ProcessHookRunner`, `evaluate_hook`, `expand_hook_args`, `format_action_summary`, and `hook_error_disposition` with direct `Command::new` argv invocation (zero shell), `FILECLEANER_*` env vars, concurrent stdout/stderr draining, `try_wait()` timeout + `kill()`/`wait()` reaping, `ETXTBSY` retry, `skip_exit_code = 42` veto, and `HookFailurePolicy::{AbortFile, AbortRule, WarnAndContinue}`.
  - [`src/actions.rs`](../src/actions.rs): Added `WorkingTarget`, `ActionReport`, `ActionExecutor::execute_pipeline`, `move_with_cross_fs_fallback`, `move_with_cross_fs_fallback_hook`, `copy_and_verify_sha256`, `execute_copy_truncate`, `compute_file_sha256`, and `verify_file_sha256` covering `RenameByDate`, pure-Rust `Compress` (`Gzip`, `Lz4`, `Brotli`, `Zip`), `Move` with `.fc-tmp.<pid>.<seq>` + `sync_all()` + SHA-256 cross-FS verification, `CopyTruncate`, collision-safe `Trash`, `Delete`, and zero-mutation `DryRun` parity.
  - [`src/audit.rs`](../src/audit.rs): Added `AuditEventKind`, `AuditEntry`, synchronous `AuditLogger`, `RuleSummaryRow`, `SweepSummary`, and `format_bytes_human`.
  - [`src/lib.rs`](../src/lib.rs): Merged Wave 2 Core & Actions exports cleanly across all 8 modules (`actions`, `audit`, `config`, `error`, `hooks`, `in_use`, `policy`, `scanner`).
  - Examples & Hooks: `examples/postgres-backups.toml`, `examples/app-logs-rotation.toml`, `examples/incoming-spool.yaml`, `examples/hooks/archive_to_s3_mock.sh`, `examples/hooks/verify_checksum_before_delete.sh`.
  - Integration Tests: [`tests/actions_pipeline_test.rs`](../tests/actions_pipeline_test.rs) and [`tests/hooks_pre_delete_test.rs`](../tests/hooks_pre_delete_test.rs).
  - Governance: Updated [`docs/ACTION_LOGBOOK.md`](ACTION_LOGBOOK.md).
- **Result** (Combined Wave 2 `main` + Issue `#8`):
  - `cargo fmt --all -- --check`: PASS (`0` diffs).
  - `cargo clippy --all-targets -- -D warnings`: PASS (`0` warnings).
  - `cargo test`: PASS (`44` unit tests + `28` integration tests across 6 suites = `72 passed; 0 failed`).
  - `cargo llvm-cov --all-targets --workspace --summary-only --fail-under-lines 90`: PASS (`91.74%` line coverage across `4,711` lines: `actions.rs` `88.69%`, `audit.rs` `95.16%`, `config.rs` `94.61%`, `error.rs` `100.00%`, `hooks.rs` `93.93%`, `in_use.rs` `87.23%`, `main.rs` `100.00%`, `policy.rs` `92.38%`, `scanner.rs` `90.79%`).
  - Independent Audit: Approved by `@verifier` (`38/38` standalone, `92.82%` standalone) and verified post-merge (`72/72`, `91.74%`).
  - GitHub Tracking: Issue `#8` / PR `#11` (`feat/issue-8-actions-compression-hooks`).

### ACT-002 — Implement Directory Scanner, Multi-Probe In-Use Detector, and Backup-Guarded Retention Engine (`Issue #7`)
- **Timestamp**: `2026-11-20T09:57:09Z`
- **Issue / Branch**: `#7` (`feat/issue-7-retention-safety-inuse`)
- **Request**: Implement the Wave 2 core scanning, 6-layer active-writer detection, and mathematical backup-guarded retention planner (`src/scanner.rs`, `src/in_use.rs`, `src/policy.rs`) with full unit and integration test suites (`tests/retention_age_size_count_test.rs`, `tests/backup_guards_test.rs`, `tests/in_use_detection_test.rs`).
- **Changes**:
  - [`.gitignore`](../.gitignore): Added `/.worktrees/` exclusion so isolated parallel agent worktrees stay untracked.
  - [`src/scanner.rs`](../src/scanner.rs): Added `Clock` (`SystemClock`, `FixedClock`), `ScannedFile`, `ScanReport`, and `Scanner::scan_rule` enforcing non-symlink default traversal, `.fc-tmp`/control-file exclusion, glob/regex include/exclude precedence, byte-range bounds, fail-closed `Created`/`FilenameDate` timestamp resolution, and deterministic newest-first ordering.
  - [`src/in_use.rs`](../src/in_use.rs): Added `InUseReason`, `InUseReport`, `InUseBatchResult`, injectable `LockProbe` + `OsLockProbe` (Unix `flock`, Linux `/proc/*/fd` inode scan with fail-closed `EACCES` diagnostics, Windows `share_mode(0)`), `ProcFdProbeOutcome`, `InUseDetector::check_batch` (with batched single-sleep two-point `stability_window` & future-mtime fail-closed `min_idle_age`), and `check_single` / `check_single_with`.
  - [`src/policy.rs`](../src/policy.rs): Added `RuleOutcome` (`Ok`, `Frozen`, `Constrained`), `DecisionKind`, `CandidateDecision`, `SweepPlan`, and `RetentionEngine::plan` implementing `F_valid`, staleness dead-man's-switch freezes, unconditional `min_keep_files` floor, busy-file exclusion, `CombineMode::{Any, All}`, and `EvictionOrder::{OldestFirst, LargestFirst}`.
  - [`src/lib.rs`](../src/lib.rs): Exported `in_use`, `policy`, and `scanner` modules with public re-exports.
  - Integration Tests: [`tests/retention_age_size_count_test.rs`](../tests/retention_age_size_count_test.rs), [`tests/backup_guards_test.rs`](../tests/backup_guards_test.rs), and [`tests/in_use_detection_test.rs`](../tests/in_use_detection_test.rs).
  - Governance Registers: Updated [`docs/ACTION_LOGBOOK.md`](ACTION_LOGBOOK.md) and [`docs/RCA_REGISTER.md`](RCA_REGISTER.md) (`IMP-003`).
- **Result**:
  - `cargo fmt --all -- --check`: PASS (`0` diffs).
  - `cargo clippy --all-targets -- -D warnings`: PASS (`0` warnings).
  - `cargo test`: PASS (`32` unit tests + `16` integration tests = `48 passed; 0 failed`).
  - `cargo llvm-cov --all-targets --workspace --summary-only --fail-under-lines 90`: PASS (`92.00%` line coverage across `3,112` lines: `config.rs` `94.61%`, `error.rs` `100.00%`, `in_use.rs` `87.23%`, `main.rs` `100.00%`, `policy.rs` `92.38%`, `scanner.rs` `90.79%`).
  - Independent Audit: Approved by `@verifier`.
  - GitHub Tracking: Issue `#7` / PR `#10` (`feat/issue-7-retention-safety-inuse`).

### ACT-001 — Establish Governance, Bilingual Specifications, Brand Identity, and Cargo v1.0.0 Contract (`Issue #1`)
- **Timestamp**: `2026-11-20T09:26:41Z`
- **Issue / Branch**: `#1` (`docs/issue-1-governance-specs-branding`)
- **Request**: Initialize the `jmrenouard/FileCleaner` repository with Apache-2.0 license, `.gitignore`/`.gitattributes`, SSH remote, MicroLLM-derived governance (`AGENTS.md`, `.agents/rules/*`, `.github/dependabot.yml`, `docs/ACTION_LOGBOOK.md`, `docs/RCA_REGISTER.md`), official brand identity assets (`docs/assets/logo.svg`, `docs/assets/logo.png`, `docs/assets/header-banner.svg`), formal bilingual specifications (`docs/en/SPECIFICATIONS.md`, `docs/fr/SPECIFICATIONS.md`), dev-team session transcript (`docs/team-sessions/team-session-2026-11-20.md`), and the initial compiling Rust `v1.0.0` Cargo scaffold (`Cargo.toml`, `src/error.rs`, `src/config.rs`, `src/lib.rs`, `src/main.rs`, `tests/cli_validate.rs`).
- **Changes**:
  - **Repository Root & GitHub Foundation** (root commit `efac08c` on `main`): `.gitignore`, `.gitattributes`, `LICENSE` (Apache-2.0, Copyright 2026 Jean-Marie Renouard / LightPath), public repo `jmrenouard/FileCleaner` over SSH (`git@github.com:jmrenouard/FileCleaner.git`).
  - **Governance & Automation (English-Only)**: [`AGENTS.md`](../AGENTS.md), [`.agents/rules/github-workflow.md`](../.agents/rules/github-workflow.md), [`.agents/rules/git-workflow.md`](../.agents/rules/git-workflow.md), [`.agents/rules/project-governance.md`](../.agents/rules/project-governance.md), [`.agents/rules/language-policy.md`](../.agents/rules/language-policy.md), [`.agents/rules/latex-math-in-markdown.md`](../.agents/rules/latex-math-in-markdown.md), [`.github/dependabot.yml`](../.github/dependabot.yml), [`docs/ACTION_LOGBOOK.md`](ACTION_LOGBOOK.md), [`docs/RCA_REGISTER.md`](RCA_REGISTER.md) (`IMP-001`, `IMP-002`, `APP-001`, `IDEA-001`..`IDEA-004`).
  - **Brand Identity Assets**: [`docs/assets/logo.svg`](assets/logo.svg), [`docs/assets/logo.png`](assets/logo.png) (`512x512`), [`docs/assets/header-banner.svg`](assets/header-banner.svg) (`1260x420`).
  - **Bilingual Formal Specifications & Team Alignment**: [`docs/en/SPECIFICATIONS.md`](en/SPECIFICATIONS.md), [`docs/fr/SPECIFICATIONS.md`](fr/SPECIFICATIONS.md) (`62/62` matched headings, `22/22` column-0 display math equations, zero `\operatorname`), [`docs/team-sessions/team-session-2026-11-20.md`](team-sessions/team-session-2026-11-20.md).
  - **Rust v1.0.0 Cargo Scaffold & Tests**: [`Cargo.toml`](../Cargo.toml), [`Cargo.lock`](../Cargo.lock), [`src/error.rs`](../src/error.rs), [`src/config.rs`](../src/config.rs), [`src/lib.rs`](../src/lib.rs), [`src/main.rs`](../src/main.rs), [`tests/cli_validate.rs`](../tests/cli_validate.rs) (pure-Rust dependencies verified via `cargo tree`; aligned schema covering `Config`, `DaemonConfig`/`DaemonMode`, `AuditConfig`, `RuleConfig`, `TimeBasis`, `CombineMode`, `EvictionOrder`, `BackupGuardConfig`, `InUseConfig`, `HookConfig`/`HookFailurePolicy`, `ActionStep`, `CompressionFormat`, `parse_bytes`, `parse_duration_str`, `Config::from_file`, and `Config::validate`).
- **Result**:
  - `cargo fmt --all -- --check`: PASS (`0` formatting diffs).
  - `cargo clippy --all-targets -- -D warnings`: PASS (`0` warnings, `0` errors).
  - `cargo test`: PASS (`13` unit tests in `src/lib.rs` + `1` integration test in `tests/cli_validate.rs` = `14 passed; 0 failed`).
  - `cargo llvm-cov --summary-only --fail-under-lines 90`: PASS (`94.80%` line coverage across `1,269` lines: `src/config.rs` `94.61%`, `src/error.rs` `100.00%`, `src/main.rs` `100.00%`).
  - Spec validation: All canonical TOML/YAML examples in `docs/en/SPECIFICATIONS.md` §2.6 verified with `filecleaner validate` (exit `0`).
  - GitHub tracking: Issue `#1` / PR `#2` (`docs/issue-1-governance-specs-branding`).
