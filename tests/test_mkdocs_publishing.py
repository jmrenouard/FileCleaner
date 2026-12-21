"""Unit and integration tests for versioned MkDocs Material publishing and IONOS deployment."""

from __future__ import annotations

import importlib.util
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path
from types import ModuleType
from typing import Any

import pytest
import yaml

REPO_ROOT = Path(__file__).resolve().parents[1]
WORKFLOW_PATH = REPO_ROOT / ".github" / "workflows" / "docs-publish.yml"
MKDOCS_CONFIG_PATH = REPO_ROOT / "mkdocs.yml"
MKDOCS_FR_CONFIG_PATH = REPO_ROOT / "mkdocs.fr.yml"
HOOKS_SCRIPT_PATH = REPO_ROOT / "scripts" / "mkdocs_hooks.py"
BUILD_SCRIPT_PATH = REPO_ROOT / "scripts" / "build_versioned_docs.py"
REQUIREMENTS_DOCS_PATH = REPO_ROOT / "requirements-docs.txt"
GITIGNORE_PATH = REPO_ROOT / ".gitignore"

SHA40_RE = re.compile(r"^[0-9a-fA-F]{40}$")


class _MkDocsYamlLoader(yaml.SafeLoader):
    """Safe YAML loader supporting PyMdownx `!!python/name:` tag references as strings."""


def _python_name_multi_constructor(
    loader: yaml.Loader,
    tag_suffix: str,
    node: yaml.Node,
) -> str:
    del loader, node
    return f"python/name:{tag_suffix}"


_MkDocsYamlLoader.add_multi_constructor(
    "tag:yaml.org,2002:python/name:",
    _python_name_multi_constructor,
)


class _AttrDict(dict[str, Any]):
    """Dictionary exposing keys as attributes to mimic MkDocsConfig in hook unit tests."""

    def __getattr__(self, key: str) -> Any:
        try:
            return self[key]
        except KeyError as exc:
            raise AttributeError(key) from exc

    def __setattr__(self, key: str, value: Any) -> None:
        self[key] = value


def _load_mkdocs_config(config_path: Path = MKDOCS_CONFIG_PATH) -> dict[str, Any]:
    assert config_path.is_file(), f"{config_path.name} must exist at repository root"
    loader = _MkDocsYamlLoader(config_path.read_text(encoding="utf-8"))
    try:
        parsed = loader.get_single_data()
    finally:
        loader.dispose()
    assert isinstance(parsed, dict), f"{config_path.name} must parse into a YAML mapping"
    return parsed


def _load_script_module(module_name: str, script_path: Path) -> ModuleType:
    assert script_path.is_file(), f"Missing script module: {script_path}"
    scripts_dir = str(script_path.parent)
    added_sys_path = False
    if scripts_dir not in sys.path:
        sys.path.insert(0, scripts_dir)
        added_sys_path = True
    try:
        spec = importlib.util.spec_from_file_location(module_name, script_path)
        assert spec is not None and spec.loader is not None, f"Cannot load spec for {script_path}"
        module = importlib.util.module_from_spec(spec)
        sys.modules[module_name] = module
        spec.loader.exec_module(module)
        return module
    finally:
        if added_sys_path and scripts_dir in sys.path:
            sys.path.remove(scripts_dir)


def _flatten_nav_paths(node: Any) -> list[str]:
    paths: list[str] = []
    if isinstance(node, str):
        paths.append(node)
    elif isinstance(node, list):
        for item in node:
            paths.extend(_flatten_nav_paths(item))
    elif isinstance(node, dict):
        for val in node.values():
            paths.extend(_flatten_nav_paths(val))
    return paths


def _find_nav_section(nav: list[Any], section_name: str) -> Any:
    for item in nav:
        if isinstance(item, dict) and section_name in item:
            return item[section_name]
    return None


def _collect_workflow_steps(job_cfg: dict[str, Any]) -> list[dict[str, Any]]:
    steps = job_cfg.get("steps", [])
    assert isinstance(steps, list)
    return [step for step in steps if isinstance(step, dict)]


# ==============================================================================
# 1. mkdocs.yml and Portal Assets Verification
# ==============================================================================


def test_mkdocs_yml_configuration_and_security_exclusions() -> None:
    """Verify mkdocs.yml Material config, Mermaid, KaTeX, mike switcher, hooks, and privacy exclusions."""
    config = _load_mkdocs_config()

    assert config.get("site_name") == "FileCleaner Documentation"
    assert config.get("site_url") == "https://filecleaner.lightpath.fr/"
    assert config.get("repo_name") == "jmrenouard/FileCleaner"
    assert config.get("repo_url") == "https://github.com/jmrenouard/FileCleaner"
    assert config.get("docs_dir") == "docs"
    assert "scripts/mkdocs_hooks.py" in config.get("hooks", [])

    theme = config.get("theme", {})
    assert isinstance(theme, dict)
    assert theme.get("name") == "material"
    assert theme.get("language") == "en"
    assert "navigation.tabs" in theme.get("features", [])
    assert "navigation.indexes" in theme.get("features", [])

    extra = config.get("extra", {})
    assert extra.get("version", {}).get("provider") == "mike"
    assert extra.get("version", {}).get("default") == "latest"

    extra_css = config.get("extra_css", [])
    assert any("katex" in item and item.endswith(".css") for item in extra_css)
    assert "stylesheets/extra.css" in extra_css

    extra_js = config.get("extra_javascript", [])
    assert "javascripts/katex.js" in extra_js
    assert any("katex.min.js" in item for item in extra_js)
    assert any("auto-render.min.js" in item for item in extra_js)

    extensions = config.get("markdown_extensions", [])
    ext_names: set[str] = set()
    superfences_cfg: dict[str, Any] = {}
    for ext in extensions:
        if isinstance(ext, str):
            ext_names.add(ext)
        elif isinstance(ext, dict):
            ext_names.update(ext.keys())
            if "pymdownx.superfences" in ext:
                superfences_cfg = ext["pymdownx.superfences"] or {}

    assert "admonition" in ext_names
    assert "pymdownx.arithmatex" in ext_names
    assert "pymdownx.superfences" in ext_names

    custom_fences = superfences_cfg.get("custom_fences", [])
    mermaid_fences = [
        fence for fence in custom_fences if isinstance(fence, dict) and fence.get("name") == "mermaid"
    ]
    assert len(mermaid_fences) == 1, "pymdownx.superfences must configure a mermaid custom fence"
    assert mermaid_fences[0].get("class") == "mermaid"
    assert "fence_code_format" in str(mermaid_fences[0].get("format", ""))

    raw_exclude = config.get("exclude_docs", "")
    exclude_text = "\n".join(raw_exclude) if isinstance(raw_exclude, list) else str(raw_exclude)
    for pattern in ("*.kdbx", "*.keyx", "*.fc-tmp", "*.pid", ".env"):
        assert pattern in exclude_text, f"exclude_docs must exclude '{pattern}'"

    nav = config.get("nav", [])
    assert isinstance(nav, list) and len(nav) == 6
    tab_names = [next(iter(entry.keys())) for entry in nav if isinstance(entry, dict)]
    assert tab_names == [
        "Home",
        "Tutorials",
        "How-To Guides",
        "Reference",
        "Explanation",
        "Releases & Governance",
    ]

    assert (REPO_ROOT / "docs" / "index.md").is_file()
    assert (REPO_ROOT / "docs" / "stylesheets" / "extra.css").is_file()
    katex_js = REPO_ROOT / "docs" / "javascripts" / "katex.js"
    assert katex_js.is_file()
    katex_js_text = katex_js.read_text(encoding="utf-8")
    assert "document$.subscribe" in katex_js_text
    assert "renderMathInElement" in katex_js_text

    alt_langs = {item.get("lang") for item in extra.get("alternate", []) if isinstance(item, dict)}
    assert {"en", "fr"} <= alt_langs
    for fr_exclude in ("/fr/", "*_fr.md", "/overview-fr.md", "/01-tutoriels/", "/02-guides-pratiques/"):
        assert fr_exclude in exclude_text, f"mkdocs.yml must exclude FR content '{fr_exclude}'"


def test_mkdocs_fr_yml_configuration_and_language_isolation() -> None:
    """Verify mkdocs.fr.yml isolates French documentation, configures Material FR, and sets alternate links."""
    config = _load_mkdocs_config(MKDOCS_FR_CONFIG_PATH)

    assert config.get("site_name") == "Documentation FileCleaner"
    assert config.get("site_url") == "https://filecleaner.lightpath.fr/fr/"
    assert config.get("docs_dir") == "docs"
    assert "scripts/mkdocs_hooks.py" in config.get("hooks", [])
    assert config.get("theme", {}).get("language") == "fr"

    alt_langs = {
        item.get("lang") for item in config.get("extra", {}).get("alternate", []) if isinstance(item, dict)
    }
    assert {"en", "fr"} <= alt_langs

    raw_exclude = config.get("exclude_docs", "")
    exclude_text = "\n".join(raw_exclude) if isinstance(raw_exclude, list) else str(raw_exclude)
    for en_exclude in ("/index.md", "/en/", "*_en.md", "/01-tutorials/", "/02-how-to-guides/", "/03-reference/", "/04-explanation/"):
        assert en_exclude in exclude_text, f"mkdocs.fr.yml must exclude EN content '{en_exclude}'"

    tab_names = [next(iter(entry.keys())) for entry in config.get("nav", []) if isinstance(entry, dict)]
    assert tab_names == [
        "Accueil",
        "Tutoriels",
        "Guides pratiques",
        "Référence",
        "Explications",
        "Versions et gouvernance",
    ]


# ==============================================================================
# 2. scripts/mkdocs_hooks.py Unit Tests
# ==============================================================================


def test_mkdocs_hooks_convert_github_alerts_and_ignore_code_blocks() -> None:
    """Verify all 5 GitHub alerts convert to Material admonitions while fenced blocks stay untouched."""
    hooks = _load_script_module("mkdocs_hooks", HOOKS_SCRIPT_PATH)

    sample = (
        "Intro paragraph.\n\n"
        "> [!NOTE]\n"
        "> Useful context line.\n\n"
        "> [!TIP]\n"
        "> Helpful optimization.\n\n"
        "> [!IMPORTANT]\n"
        "> Essential requirement.\n\n"
        "> [!WARNING]\n"
        "> Watch out for drift.\n\n"
        "> [!CAUTION]\n"
        "> High risk operation.\n\n"
        "```markdown\n"
        "> [!NOTE]\n"
        "> Literal example inside fenced code.\n"
        "```\n"
    )

    converted = hooks.convert_github_alerts(sample)

    assert "!!! note" in converted
    assert "!!! tip" in converted
    assert "!!! info" in converted
    assert "!!! warning" in converted
    assert "!!! danger" in converted
    assert "Useful context line." in converted
    assert "High risk operation." in converted

    fenced_part = converted.split("```markdown", 1)[1]
    assert "> [!NOTE]" in fenced_part
    outside_fenced = converted.split("```markdown", 1)[0]
    for marker in ("[!" + tag + "]" for tag in ("NOTE", "TIP", "IMPORTANT", "WARNING", "CAUTION")):
        assert marker not in outside_fenced


def test_mkdocs_hooks_gfm_slugify() -> None:
    """Verify gfm_slugify produces GitHub-compatible TOC anchors across EN and FR headings."""
    hooks = _load_script_module("mkdocs_hooks", HOOKS_SCRIPT_PATH)

    assert hooks.gfm_slugify("Documentation & Governance Hub") == "documentation--governance-hub"
    assert hooks.gfm_slugify("9-Target Cross-Compilation Matrix") == "9-target-cross-compilation-matrix"
    assert hooks.gfm_slugify("Why FileCleaner?") == "why-filecleaner"
    assert (
        hooks.gfm_slugify("Matrice de compilation croisée (9 cibles)")
        == "matrice-de-compilation-croisée-9-cibles"
    )
    assert hooks.gfm_slugify("cli_flags") == "cli_flags"
    assert hooks.gfm_slugify("Alpha Beta", separator="_") == "alpha_beta"


def test_mkdocs_hooks_rewrite_relative_links_virtual_html_and_exclusions() -> None:
    """Verify virtual doc links, HTML <img src> depth, GitHub blob URLs, and excluded target neutralization."""
    hooks = _load_script_module("mkdocs_hooks", HOOKS_SCRIPT_PATH)

    overview_md = (
        '<img src="docs/assets/header-banner.svg" alt="Banner" />\n'
        '<img src="docs/assets/logo.svg" alt="Logo" />\n'
        "- [French](README.fr.md)\n"
        "- [English](README.md)\n"
        "- [Changelog](CHANGELOG.md)\n"
        "- [Portal](docs/index.md)\n"
        "- [HOWTO](docs/en/HOWTO.md)\n"
        "- [ConfigSrc](src/config.rs)\n"
        "- [Vault](secrets.kdbx)\n"
        "- [Key](vault.keyx)\n"
        "- [Stage](temp.fc-tmp)\n"
        "- [Pid](daemon.pid)\n"
        "- [Env](.env)\n"
        "```markdown\n"
        '[Preserved](README.fr.md)\n'
        '<img src="docs/assets/logo.svg" />\n'
        "```\n"
    )

    rewritten_overview = hooks.rewrite_relative_links(
        overview_md,
        page_src_path="overview-en.md",
        ref="v1.0.1",
        use_directory_urls=True,
    )
    outside_fence, fenced_part = rewritten_overview.split("```markdown", 1)

    assert '<img src="../assets/header-banner.svg"' in outside_fence
    assert '<img src="../assets/logo.svg"' in outside_fence
    assert "](overview-fr.md)" in outside_fence
    assert "](overview-en.md)" in outside_fence
    assert "](CHANGELOG.md)" in outside_fence
    assert "](index.md)" in outside_fence
    assert "](en/HOWTO.md)" in outside_fence
    assert "](https://github.com/jmrenouard/FileCleaner/blob/v1.0.1/src/config.rs)" in outside_fence

    for forbidden_target in ("secrets.kdbx", "vault.keyx", "temp.fc-tmp", "daemon.pid", "(.env)"):
        assert forbidden_target not in outside_fence
    for kept_label in ("Vault", "Key", "Stage", "Pid", "Env"):
        assert kept_label in outside_fence

    assert "[Preserved](README.fr.md)" in fenced_part
    assert '<img src="docs/assets/logo.svg" />' in fenced_part

    rewritten_flat = hooks.rewrite_relative_links(
        '<img src="docs/assets/header-banner.svg" alt="Banner" />\n',
        page_src_path="overview-en.md",
        ref="v1.0.1",
        use_directory_urls=False,
    )
    assert '<img src="assets/header-banner.svg"' in rewritten_flat

    user_guide_md = (
        '<img src="../assets/header-banner.svg" alt="User Guide" />\n'
        "- [README](../../README.md)\n"
        "- [README FR](../../README.fr.md)\n"
        "- [Changelog](../../CHANGELOG.md)\n"
        "- [Portal](../index.md)\n"
        "- [ConfigSrc](../../src/config.rs)\n"
    )
    rewritten_ug = hooks.rewrite_relative_links(
        user_guide_md,
        page_src_path="en/USER_GUIDE.md",
        ref="v1.0.1",
        use_directory_urls=True,
    )
    assert '<img src="../../assets/header-banner.svg"' in rewritten_ug
    assert "](../overview-en.md)" in rewritten_ug
    assert "](../overview-fr.md)" in rewritten_ug
    assert "](../CHANGELOG.md)" in rewritten_ug
    assert "](../index.md)" in rewritten_ug
    assert "](https://github.com/jmrenouard/FileCleaner/blob/v1.0.1/src/config.rs)" in rewritten_ug


def test_mkdocs_hooks_diataxis_depth_links_and_historical_fallbacks(tmp_path: Path) -> None:
    """Verify depth-1/depth-2 Diataxis rewriting, v1.0.1 docs/docs/ fix, and v1.0.0/v1.0.1 quadrant fallbacks."""
    hooks = _load_script_module("mkdocs_hooks", HOOKS_SCRIPT_PATH)

    depth1_md = (
        "- [Root](../../README.md)\n"
        "- [RootFR](../../README.fr.md)\n"
        "- [Changelog](../../CHANGELOG.md)\n"
        "- [Portal](../index.md)\n"
        "- [Engine](../../src/engine.rs)\n"
        "- [Ref](../03-reference/cli-and-scripts/cli-commands-and-exit-codes.md)\n"
    )
    rewritten_d1 = hooks.rewrite_relative_links(
        depth1_md,
        page_src_path="01-tutorials/01-local-retention-sandbox.md",
        ref="main",
    )
    assert "](../overview-en.md)" in rewritten_d1
    assert "](../overview-fr.md)" in rewritten_d1
    assert "](../CHANGELOG.md)" in rewritten_d1
    assert "](../index.md)" in rewritten_d1
    assert "](https://github.com/jmrenouard/FileCleaner/blob/main/src/engine.rs)" in rewritten_d1
    assert "](../03-reference/cli-and-scripts/cli-commands-and-exit-codes.md)" in rewritten_d1

    depth2_md = (
        "- [Root](../../../README.md)\n"
        "- [RootFR](../../../README.fr.md)\n"
        "- [Changelog](../../../CHANGELOG.md)\n"
        "- [Portal](../../index.md)\n"
        "- [Config](../../../src/config.rs)\n"
        "- [Ref](../../03-reference/configuration/config-schema-and-invariants.md)\n"
    )
    rewritten_d2 = hooks.rewrite_relative_links(
        depth2_md,
        page_src_path="02-how-to-guides/deployment/deploy-filecleaner-docker-and-systemd.md",
        ref="main",
    )
    assert "](../../overview-en.md)" in rewritten_d2
    assert "](../../overview-fr.md)" in rewritten_d2
    assert "](../../CHANGELOG.md)" in rewritten_d2
    assert "](../../index.md)" in rewritten_d2
    assert "](https://github.com/jmrenouard/FileCleaner/blob/main/src/config.rs)" in rewritten_d2
    assert "](../../03-reference/configuration/config-schema-and-invariants.md)" in rewritten_d2

    # Historical v1.0.1: has en/HOWTO.md & fr/HOWTO.md, lacks quadrant dirs, has docs/docs/ links in release notes
    v101_docs = tmp_path / "v101_docs"
    (v101_docs / "en").mkdir(parents=True)
    (v101_docs / "fr").mkdir(parents=True)
    for rel in (
        "en/HOWTO.md",
        "fr/HOWTO.md",
        "en/COOKBOOK_EXAMPLES.md",
        "en/USER_GUIDE.md",
        "en/SPECIFICATIONS.md",
    ):
        (v101_docs / rel).write_text(f"# {rel}\n", encoding="utf-8")

    rn_v101 = hooks.rewrite_relative_links(
        "- [`docs/en/HOWTO.md`](docs/en/HOWTO.md)\n- [`docs/fr/HOWTO.md`](docs/fr/HOWTO.md)\n",
        page_src_path="RELEASE_NOTES_v1.0.1.md",
        ref="v1.0.1",
        docs_dir=v101_docs,
    )
    assert "](en/HOWTO.md)" in rn_v101
    assert "](fr/HOWTO.md)" in rn_v101
    assert "](docs/en/HOWTO.md)" not in rn_v101

    portal_links = (
        "- [T](01-tutorials/index.md)\n"
        "- [T1](01-tutorials/01-local-retention-sandbox.md)\n"
        "- [H](02-how-to-guides/index.md)\n"
        "- [R](03-reference/index.md)\n"
        "- [E](04-explanation/index.md)\n"
    )
    rewritten_v101 = hooks.rewrite_relative_links(
        portal_links,
        page_src_path="index.md",
        ref="v1.0.1",
        docs_dir=v101_docs,
    )
    assert "- [T](en/HOWTO.md)" in rewritten_v101
    assert "- [T1](en/HOWTO.md)" in rewritten_v101
    assert "- [H](en/COOKBOOK_EXAMPLES.md)" in rewritten_v101
    assert "- [R](en/USER_GUIDE.md)" in rewritten_v101
    assert "- [E](en/SPECIFICATIONS.md)" in rewritten_v101

    # Historical v1.0.0: lacks quadrant dirs AND lacks en/HOWTO.md -> 01-tutorials falls back to overview-en.md
    v100_docs = tmp_path / "v100_docs"
    (v100_docs / "en").mkdir(parents=True)
    for rel in ("en/COOKBOOK_EXAMPLES.md", "en/USER_GUIDE.md", "en/SPECIFICATIONS.md"):
        (v100_docs / rel).write_text(f"# {rel}\n", encoding="utf-8")

    rewritten_v100 = hooks.rewrite_relative_links(
        portal_links,
        page_src_path="index.md",
        ref="v1.0.0",
        docs_dir=v100_docs,
    )
    assert "- [T](overview-en.md)" in rewritten_v100
    assert "- [T1](overview-en.md)" in rewritten_v100
    assert "- [H](en/COOKBOOK_EXAMPLES.md)" in rewritten_v100
    assert "- [R](en/USER_GUIDE.md)" in rewritten_v100
    assert "- [E](en/SPECIFICATIONS.md)" in rewritten_v100

    # Modern docs_dir: preserves quadrant links and resolves directory link to index.md
    modern_docs = tmp_path / "modern_docs"
    for quadrant in ("01-tutorials", "02-how-to-guides", "03-reference", "04-explanation"):
        (modern_docs / quadrant).mkdir(parents=True)
        (modern_docs / quadrant / "index.md").write_text(f"# {quadrant}\n", encoding="utf-8")
    (modern_docs / "01-tutorials" / "01-local-retention-sandbox.md").write_text("# Lab\n", encoding="utf-8")

    rewritten_modern = hooks.rewrite_relative_links(
        "- [T](01-tutorials/index.md)\n- [TDir](01-tutorials/)\n- [T1](01-tutorials/01-local-retention-sandbox.md)\n",
        page_src_path="index.md",
        ref="main",
        docs_dir=modern_docs,
    )
    assert "- [T](01-tutorials/index.md)" in rewritten_modern
    assert "- [TDir](01-tutorials/index.md)" in rewritten_modern
    assert "- [T1](01-tutorials/01-local-retention-sandbox.md)" in rewritten_modern


def test_mkdocs_hooks_prune_nav_for_existing_files_and_discover_release_notes(tmp_path: Path) -> None:
    """Verify nav pruning removes missing entries/sections, keeps virtual docs, and sorts release notes."""
    hooks = _load_script_module("mkdocs_hooks", HOOKS_SCRIPT_PATH)

    docs_dir = tmp_path / "docs"
    docs_dir.mkdir()
    (docs_dir / "index.md").write_text("# Home\n", encoding="utf-8")
    (docs_dir / "ACTION_LOGBOOK.md").write_text("# Logbook\n", encoding="utf-8")
    (docs_dir / "RELEASE_NOTES_v1.0.0.md").write_text("# v1.0.0\n", encoding="utf-8")
    (docs_dir / "RELEASE_NOTES_v1.0.1.md").write_text("# v1.0.1\n", encoding="utf-8")
    (docs_dir / "RELEASE_NOTES_v1.10.0.md").write_text("# v1.10.0\n", encoding="utf-8")
    (tmp_path / "README.md").write_text("# English Overview\n", encoding="utf-8")
    (tmp_path / "CHANGELOG.md").write_text("# Changelog\n", encoding="utf-8")
    # Note: README.fr.md intentionally omitted to verify missing virtual doc is pruned

    nav = [
        {"Home": "index.md"},
        {
            "How-To Guides": [
                {"Deployment": ["02-how-to-guides/deployment/missing.md"]},
                "MISSING_DOC.md",
            ]
        },
        {
            "Explanation": [
                {"Overview (English)": "overview-en.md"},
                {"Aperçu (Français)": "overview-fr.md"},
            ]
        },
        {
            "Releases & Governance": [
                {"Changelog": "CHANGELOG.md"},
                {"Release Notes v9.9.9": "RELEASE_NOTES_v9.9.9.md"},
                {"Action Logbook": "ACTION_LOGBOOK.md"},
            ]
        },
    ]

    pruned = hooks.prune_nav_for_existing_files(nav, docs_dir, tmp_path)
    all_paths = _flatten_nav_paths(pruned)

    assert "index.md" in all_paths
    assert "overview-en.md" in all_paths
    assert "overview-fr.md" not in all_paths
    assert "MISSING_DOC.md" not in all_paths
    assert "02-how-to-guides/deployment/missing.md" not in all_paths
    assert "RELEASE_NOTES_v9.9.9.md" not in all_paths
    assert _find_nav_section(pruned, "How-To Guides") is None

    releases_section = _find_nav_section(pruned, "Releases & Governance")
    assert releases_section is not None
    release_paths = _flatten_nav_paths(releases_section)
    assert "CHANGELOG.md" in release_paths
    assert "ACTION_LOGBOOK.md" in release_paths
    for note in ("RELEASE_NOTES_v1.10.0.md", "RELEASE_NOTES_v1.0.1.md", "RELEASE_NOTES_v1.0.0.md"):
        assert note in release_paths

    assert release_paths.index("RELEASE_NOTES_v1.10.0.md") < release_paths.index("RELEASE_NOTES_v1.0.1.md")
    assert release_paths.index("RELEASE_NOTES_v1.0.1.md") < release_paths.index("RELEASE_NOTES_v1.0.0.md")


def test_mkdocs_hooks_on_config_edit_uri_and_virtual_edit_url(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    """Verify on_config sets edit_uri on main/WORKTREE, clears on tags, attaches gfm_slugify, and manages edit_url."""
    hooks = _load_script_module("mkdocs_hooks", HOOKS_SCRIPT_PATH)
    docs_dir = tmp_path / "docs"
    docs_dir.mkdir()
    (docs_dir / "index.md").write_text("# Home\n", encoding="utf-8")

    monkeypatch.setenv("FILECLEANER_DOCS_REF", "WORKTREE")
    monkeypatch.setenv("FILECLEANER_DOCS_SITE_URL", "https://filecleaner.lightpath.fr/main")
    cfg_main = _AttrDict(
        {
            "docs_dir": str(docs_dir),
            "site_url": "",
            "edit_uri": "",
            "repo_url": "https://github.com/jmrenouard/FileCleaner",
            "mdx_configs": {"toc": {"permalink": True}},
            "nav": [{"Home": "index.md"}],
        }
    )
    hooks.on_config(cfg_main)
    assert cfg_main["edit_uri"] == "edit/main/docs/"
    assert cfg_main["site_url"] == "https://filecleaner.lightpath.fr/main/"
    assert cfg_main["mdx_configs"]["toc"]["slugify"] is hooks.gfm_slugify

    class _FakeFile:
        def __init__(self, src_uri: str) -> None:
            self.src_uri = src_uri
            self.src_path = src_uri

    class _FakeFiles:
        def get_file_from_path(self, path: str) -> None:
            del path
            return None

    class _FakePage:
        def __init__(self, src_uri: str, edit_url: str | None) -> None:
            self.file = _FakeFile(src_uri)
            self.edit_url = edit_url

    page_main = _FakePage(
        "overview-en.md",
        "https://github.com/jmrenouard/FileCleaner/edit/main/docs/overview-en.md",
    )
    hooks.on_page_markdown("# Overview\n", page_main, cfg_main, _FakeFiles())
    assert page_main.edit_url == "https://github.com/jmrenouard/FileCleaner/edit/main/README.md"

    monkeypatch.setenv("FILECLEANER_DOCS_REF", "v1.0.1")
    cfg_tag = _AttrDict(
        {
            "docs_dir": str(docs_dir),
            "site_url": "",
            "edit_uri": "edit/main/docs/",
            "repo_url": "https://github.com/jmrenouard/FileCleaner",
            "mdx_configs": {"toc": {}},
            "nav": [],
        }
    )
    hooks.on_config(cfg_tag)
    assert cfg_tag["edit_uri"] == ""

    page_tag = _FakePage(
        "overview-en.md",
        "https://github.com/jmrenouard/FileCleaner/edit/main/docs/overview-en.md",
    )
    hooks.on_page_markdown("# Overview\n", page_tag, cfg_tag, _FakeFiles())
    assert page_tag.edit_url is None or not page_tag.edit_url


def test_mkdocs_hooks_fr_language_isolation_and_alternate_links(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    """Verify FR config syncs alternate links, strips fr/ nav prefix, and rewrites cross-language URLs."""
    hooks = _load_script_module("mkdocs_hooks_fr", HOOKS_SCRIPT_PATH)
    docs_dir = tmp_path / "docs"
    (docs_dir / "fr" / "01-tutoriels").mkdir(parents=True)
    (docs_dir / "fr" / "index.md").write_text("# Accueil\n", encoding="utf-8")
    (docs_dir / "fr" / "01-tutoriels" / "index.md").write_text("# Tutoriels\n", encoding="utf-8")
    (tmp_path / "README.md").write_text("# EN\n", encoding="utf-8")
    (tmp_path / "README.fr.md").write_text("# FR\n", encoding="utf-8")

    monkeypatch.setenv("FILECLEANER_DOCS_REF", "WORKTREE")
    monkeypatch.setenv("FILECLEANER_DOCS_SITE_URL", "https://filecleaner.lightpath.fr/v1.0.1/")
    cfg_fr = _AttrDict(
        {
            "docs_dir": str(docs_dir),
            "site_url": "https://filecleaner.lightpath.fr/fr/",
            "edit_uri": "",
            "repo_url": "https://github.com/jmrenouard/FileCleaner",
            "theme": {"language": "fr"},
            "extra": {
                "alternate": [
                    {"name": "Français", "link": "/main/fr/", "lang": "fr"},
                    {"name": "English", "link": "/main/", "lang": "en"},
                ]
            },
            "mdx_configs": {"toc": {}},
            "nav": [
                {"Accueil": "fr/index.md"},
                {"Tutoriels": ["fr/01-tutoriels/index.md"]},
            ],
        }
    )
    hooks.on_config(cfg_fr)
    assert cfg_fr["site_url"] == "https://filecleaner.lightpath.fr/v1.0.1/fr/"
    alt_map = {item["lang"]: item["link"] for item in cfg_fr["extra"]["alternate"]}
    assert alt_map == {"en": "/v1.0.1/", "fr": "/v1.0.1/fr/"}
    assert cfg_fr["extra"]["seo_hreflang"] == [
        {"lang": "en", "href": "https://filecleaner.lightpath.fr/v1.0.1/"},
        {"lang": "fr", "href": "https://filecleaner.lightpath.fr/v1.0.1/fr/"},
        {"lang": "x-default", "href": "https://filecleaner.lightpath.fr/v1.0.1/"},
    ]
    assert cfg_fr["extra"]["cf_beacon_token"] == hooks.DEFAULT_CF_BEACON_TOKEN
    assert cfg_fr["extra"]["homepage_title"] == "FileCleaner — Nettoyage & Gestion de Fichiers"

    (docs_dir / "ACTION_LOGBOOK.md").write_text("# Action Logbook\n", encoding="utf-8")
    (docs_dir / "team-sessions").mkdir(exist_ok=True)
    (docs_dir / "team-sessions" / "team-session-2026-11-20.md").write_text("# Team\n", encoding="utf-8")
    en_sub_cfg = _AttrDict({"docs_dir": str(docs_dir), "site_url": "https://filecleaner.lightpath.fr/v1.0.1/", "theme": {"language": "en"}})
    fr_sub_cfg = _AttrDict({"docs_dir": str(docs_dir), "site_url": "https://filecleaner.lightpath.fr/v1.0.1/fr/", "theme": {"language": "fr"}})
    assert hooks.resolve_page_hreflang("ACTION_LOGBOOK.md", en_sub_cfg) == [
        {"lang": "en", "href": "https://filecleaner.lightpath.fr/v1.0.1/ACTION_LOGBOOK/"},
        {"lang": "fr", "href": "https://filecleaner.lightpath.fr/v1.0.1/fr/ACTION_LOGBOOK/"},
        {"lang": "x-default", "href": "https://filecleaner.lightpath.fr/v1.0.1/ACTION_LOGBOOK/"},
    ]
    assert hooks.resolve_page_hreflang("ACTION_LOGBOOK.md", fr_sub_cfg) == [
        {"lang": "en", "href": "https://filecleaner.lightpath.fr/v1.0.1/ACTION_LOGBOOK/"},
        {"lang": "fr", "href": "https://filecleaner.lightpath.fr/v1.0.1/fr/ACTION_LOGBOOK/"},
        {"lang": "x-default", "href": "https://filecleaner.lightpath.fr/v1.0.1/ACTION_LOGBOOK/"},
    ]
    assert hooks.resolve_page_hreflang("team-sessions/team-session-2026-11-20.md", en_sub_cfg) == [
        {"lang": "en", "href": "https://filecleaner.lightpath.fr/v1.0.1/team-sessions/team-session-2026-11-20/"},
        {"lang": "x-default", "href": "https://filecleaner.lightpath.fr/v1.0.1/team-sessions/team-session-2026-11-20/"},
    ]
    assert cfg_fr["nav"] == [
        {"Accueil": "index.md"},
        {"Tutoriels": ["01-tutoriels/index.md"]},
    ]

    rewritten_fr = hooks.rewrite_relative_links(
        "[English](../../../README.md) · [Home](../index.md)",
        page_src_path="fr/01-tutoriels/index.md",
        output_src_path="01-tutoriels/index.md",
        lang="fr",
        site_url="https://filecleaner.lightpath.fr/main/fr/",
        docs_dir=docs_dir,
    )
    assert "](/main/overview-en/)" in rewritten_fr
    assert "](../index.md)" in rewritten_fr

    rewritten_en = hooks.rewrite_relative_links(
        "[Français](README.fr.md)",
        page_src_path="overview-en.md",
        lang="en",
        site_url="https://filecleaner.lightpath.fr/main/",
        docs_dir=docs_dir,
    )
    assert "](/main/fr/overview-fr/)" in rewritten_en


def test_mkdocs_hooks_importable_without_mkdocs_or_pathspec(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    """Verify scripts/mkdocs_hooks.py imports and runs helper/hook functions without mkdocs or pathspec installed."""
    for blocked in (
        "mkdocs",
        "mkdocs.structure",
        "mkdocs.structure.files",
        "pathspec",
        "pathspec.gitignore",
    ):
        monkeypatch.setitem(sys.modules, blocked, None)

    try:
        hooks = _load_script_module("mkdocs_hooks_no_deps", HOOKS_SCRIPT_PATH)
        assert "!!! note" in hooks.convert_github_alerts("> [!NOTE]\n> Works without mkdocs.")
        assert hooks.gfm_slugify("Backup Guard") == "backup-guard"
        assert "](../overview-en.md)" in hooks.rewrite_relative_links(
            "[Root](../../README.md)",
            "en/USER_GUIDE.md",
        )
        docs_dir = tmp_path / "docs"
        docs_dir.mkdir()
        (docs_dir / "index.md").write_text("# Home\n", encoding="utf-8")
        cfg = _AttrDict(
            {
                "docs_dir": str(docs_dir),
                "site_url": "",
                "edit_uri": "",
                "mdx_configs": {"toc": {}},
                "nav": [{"Home": "index.md"}],
            }
        )
        hooks.on_config(cfg)
        assert cfg["edit_uri"] == "edit/main/docs/"
    finally:
        sys.modules.pop("mkdocs_hooks_no_deps", None)


# ==============================================================================
# 3. scripts/build_versioned_docs.py Unit & Integration Tests
# ==============================================================================


def test_build_versioned_docs_parse_semver_tag_and_manifest_ordering() -> None:
    """Verify semver parsing, numeric descending sorting, alias assignment, and empty fallback."""
    builder = _load_script_module("build_versioned_docs", BUILD_SCRIPT_PATH)

    assert builder.parse_semver_tag("v1.0.0") == (1, 0, 0)
    assert builder.parse_semver_tag("v1.0.1") == (1, 0, 1)
    assert builder.parse_semver_tag("v1.10.0") == (1, 10, 0)
    assert builder.parse_semver_tag("main") is None
    assert builder.parse_semver_tag("latest") is None
    assert builder.parse_semver_tag("v1.0") is None

    manifest = builder.build_versions_manifest(
        ["v1.0.0", "v1.2.0", "v1.10.0", "v1.0.1"],
        include_main=True,
    )
    versions = [entry["version"] for entry in manifest]

    # Numeric semver descending puts v1.10.0 before v1.2.0 before v1.0.1 before v1.0.0
    assert versions.index("v1.10.0") < versions.index("v1.2.0")
    assert versions.index("v1.2.0") < versions.index("v1.0.1")
    assert versions.index("v1.0.1") < versions.index("v1.0.0")

    by_version = {entry["version"]: entry for entry in manifest}
    assert "latest" in by_version["v1.10.0"]["aliases"]
    assert "latest" not in by_version["v1.0.1"]["aliases"]
    assert "main" in by_version
    assert "dev" in by_version["main"]["aliases"]

    fallback_main = builder.build_versions_manifest([], include_main=True)
    assert len(fallback_main) == 1
    assert fallback_main[0]["version"] == "main"
    assert "latest" in fallback_main[0]["aliases"]
    assert "dev" in fallback_main[0]["aliases"]

    assert builder.build_versions_manifest([], include_main=False) == []


def test_build_versioned_site_rejects_protected_or_ancestor_output_dirs(tmp_path: Path) -> None:
    """Verify build_versioned_site refuses to overwrite repo root, ancestors, or protected subdirectories."""
    builder = _load_script_module("build_versioned_docs", BUILD_SCRIPT_PATH)
    repo_dir = tmp_path / "repo"
    docs_dir = repo_dir / "docs"
    src_dir = repo_dir / "src"
    git_dir = repo_dir / ".git"
    docs_dir.mkdir(parents=True)
    src_dir.mkdir(parents=True)
    git_dir.mkdir(parents=True)
    sentinel = docs_dir / "keep.md"
    sentinel.write_text("# Keep\n", encoding="utf-8")

    for forbidden_out in (
        repo_dir,
        tmp_path,
        git_dir,
        docs_dir,
        docs_dir / "nested",
        src_dir,
    ):
        with pytest.raises(ValueError, match="protected"):
            builder.build_versioned_site(repo_root=repo_dir, output_dir=forbidden_out, skip_tags=True)
        assert sentinel.is_file()


def test_build_versioned_docs_render_htaccess_and_redirect_html() -> None:
    """Verify .htaccess rules (HTTPS 301, /latest/ & /dev/ 302, no Indexes) and redirect HTML."""
    builder = _load_script_module("build_versioned_docs", BUILD_SCRIPT_PATH)

    htaccess = builder.render_htaccess("v1.0.1", main_version="main")
    assert "Options -Indexes" in htaccess
    assert "DirectoryIndex index.html" in htaccess
    assert "RewriteEngine On" in htaccess
    assert "RewriteBase /" in htaccess
    assert "X-Content-Type-Options" in htaccess
    assert "R=301" in htaccess
    assert "^latest(?:/(.*))?$" in htaccess
    assert "/v1.0.1/$1" in htaccess
    assert "^dev(?:/(.*))?$" in htaccess
    assert "/main/$1" in htaccess
    assert "R=302" in htaccess
    assert "ErrorDocument 404 /v1.0.1/404.html" in htaccess
    assert "SetEnvIf Request_URI" in htaccess
    assert 'X-Robots-Tag "noindex, follow" env=NOINDEX_DOC' in htaccess
    assert "<If " not in htaccess
    assert "no-cache, no-store, must-revalidate" in htaccess
    assert "Sitemap: https://filecleaner.lightpath.fr/sitemap.xml" in builder.render_robots_txt("https://filecleaner.lightpath.fr")
    assert "<sitemapindex" in builder.render_root_sitemap_xml(["https://filecleaner.lightpath.fr/v1.0.1/sitemap.xml"])
    assert "https://filecleaner.lightpath.fr/v1.0.1/" in builder.render_llms_txt("https://filecleaner.lightpath.fr", "v1.0.1")
    assert "26999CE6D22B64092F4F3CB9159AC386" in builder.BINGSITEAUTH_XML

    redirect_html = builder.render_redirect_html("/v1.0.1/", "FileCleaner Documentation")
    assert "<!doctype html>" in redirect_html.lower()
    assert "FileCleaner Documentation" in redirect_html
    assert 'http-equiv="refresh"' in redirect_html.lower()
    assert "/v1.0.1/" in redirect_html


def test_build_versioned_docs_end_to_end_worktree_v101_and_v100(tmp_path: Path) -> None:
    """End-to-end build of WORKTREE + v1.0.1 + v1.0.0 asserting manifest, redirects, assets, and zero secret leaks."""
    if importlib.util.find_spec("mkdocs") is None:
        pytest.skip("mkdocs optional extra not installed in current test environment")
    if not (REPO_ROOT / ".git").exists() or shutil.which("git") is None:
        pytest.skip("Git repository metadata required for multi-version tag build test")

    tag_probe = subprocess.run(
        ["git", "-C", str(REPO_ROOT), "tag", "--list"],
        capture_output=True,
        text=True,
        check=False,
    )
    available_tags = set(tag_probe.stdout.splitlines())
    if tag_probe.returncode != 0 or not {"v1.0.1", "v1.0.0"}.issubset(available_tags):
        pytest.skip("Tags v1.0.1 and v1.0.0 not both available in local Git clone")

    out_dir = tmp_path / "site_dist"
    proc = subprocess.run(
        [
            sys.executable,
            str(BUILD_SCRIPT_PATH),
            "--output",
            str(out_dir),
            "--base-url",
            "https://filecleaner.lightpath.fr",
            "--main-ref",
            "WORKTREE",
            "--tags",
            "v1.0.1",
            "v1.0.0",
        ],
        cwd=str(REPO_ROOT),
        capture_output=True,
        text=True,
        check=False,
    )
    assert proc.returncode == 0, f"build_versioned_docs.py failed:\nSTDOUT:\n{proc.stdout}\nSTDERR:\n{proc.stderr}"

    expected_files = [
        out_dir / "versions.json",
        out_dir / "index.html",
        out_dir / "fr" / "index.html",
        out_dir / ".htaccess",
        out_dir / "robots.txt",
        out_dir / "sitemap.xml",
        out_dir / "llms.txt",
        out_dir / "BingSiteAuth.xml",
        out_dir / "latest" / "index.html",
        out_dir / "dev" / "index.html",
        out_dir / "main" / "index.html",
        out_dir / "main" / "versions.json",
        out_dir / "main" / "fr" / "index.html",
        out_dir / "main" / "fr" / "03-reference" / "index.html",
        out_dir / "main" / "stylesheets" / "extra.css",
        out_dir / "main" / "javascripts" / "katex.js",
        out_dir / "v1.0.1" / "index.html",
        out_dir / "v1.0.1" / "fr" / "index.html",
        out_dir / "v1.0.0" / "index.html",
        out_dir / "v1.0.0" / "fr" / "index.html",
    ]
    for path in expected_files:
        assert path.is_file(), f"Expected built artifact missing: {path}"

    assert '<html lang="fr"' in (out_dir / "main" / "fr" / "index.html").read_text(encoding="utf-8")
    assert '<html lang="en"' in (out_dir / "main" / "index.html").read_text(encoding="utf-8")

    v101_en = (out_dir / "v1.0.1" / "index.html").read_text(encoding="utf-8")
    v101_fr = (out_dir / "v1.0.1" / "fr" / "index.html").read_text(encoding="utf-8")
    assert "<title>FileCleaner Documentation</title>" in v101_en
    assert "<title>FileCleaner — Nettoyage & Gestion de Fichiers</title>" in v101_fr
    assert "<title>Accueil</title>" not in v101_fr
    assert "FileCleaner Documentation - FileCleaner Documentation" not in v101_en
    assert 'href="https://filecleaner.lightpath.fr/v1.0.1/" hreflang="en"' in v101_en
    assert 'href="https://filecleaner.lightpath.fr/v1.0.1/fr/" hreflang="fr"' in v101_en
    assert 'href="https://filecleaner.lightpath.fr/v1.0.1/" hreflang="x-default"' in v101_en
    assert 'href="https://filecleaner.lightpath.fr/v1.0.1/" hreflang="en"' in v101_fr
    main_en_log = (out_dir / "main" / "ACTION_LOGBOOK" / "index.html").read_text(encoding="utf-8")
    main_fr_log = (out_dir / "main" / "fr" / "ACTION_LOGBOOK" / "index.html").read_text(encoding="utf-8")
    main_en_team = (out_dir / "main" / "team-sessions" / "team-session-2026-11-20" / "index.html").read_text(encoding="utf-8")
    assert 'href="https://filecleaner.lightpath.fr/main/ACTION_LOGBOOK/" hreflang="en"' in main_en_log
    assert 'href="https://filecleaner.lightpath.fr/main/fr/ACTION_LOGBOOK/" hreflang="fr"' in main_en_log
    assert 'href="https://filecleaner.lightpath.fr/main/ACTION_LOGBOOK/" hreflang="en"' in main_fr_log
    assert 'href="https://filecleaner.lightpath.fr/main/fr/ACTION_LOGBOOK/" hreflang="fr"' in main_fr_log
    assert 'href="https://filecleaner.lightpath.fr/main/team-sessions/team-session-2026-11-20/" hreflang="en"' in main_en_team
    assert 'hreflang="fr"' not in main_en_team
    assert 'property="og:title"' in v101_en
    assert 'name="twitter:card"' in v101_en
    assert '"@type":"SoftwareApplication"' in v101_en
    assert "9972009f5a4a4d97967aeb75a5ef1c6a" in v101_en
    root_sitemap = (out_dir / "sitemap.xml").read_text(encoding="utf-8")
    assert "https://filecleaner.lightpath.fr/v1.0.1/sitemap.xml" in root_sitemap
    assert "https://filecleaner.lightpath.fr/v1.0.1/fr/sitemap.xml" in root_sitemap

    fr_versions = json.loads((out_dir / "main" / "versions.json").read_text(encoding="utf-8"))
    fr_by_ver = {entry["version"]: entry for entry in fr_versions}
    assert "../main/fr" in fr_by_ver
    assert "../v1.0.1/fr" in fr_by_ver
    assert "fr" in fr_by_ver["../main/fr"]["aliases"]

    manifest = json.loads((out_dir / "versions.json").read_text(encoding="utf-8"))
    assert isinstance(manifest, list)
    versions_order = [entry["version"] for entry in manifest]
    assert versions_order.index("v1.0.1") < versions_order.index("v1.0.0")

    by_version = {entry["version"]: entry for entry in manifest}
    assert "v1.0.1" in by_version
    assert "v1.0.0" in by_version
    assert "latest" in by_version["v1.0.1"]["aliases"]
    assert "latest" not in by_version["v1.0.0"]["aliases"]
    assert "main" in by_version
    assert "dev" in by_version["main"]["aliases"]

    htaccess_text = (out_dir / ".htaccess").read_text(encoding="utf-8")
    assert "/v1.0.1/$1" in htaccess_text
    assert "/main/$1" in htaccess_text

    leaked_sensitive = [
        p.relative_to(out_dir).as_posix()
        for p in out_dir.rglob("*")
        if p.is_file()
        and (
            p.suffix.lower() in {".kdbx", ".keyx", ".fc-tmp"}
            or p.name.lower() == ".env"
            or p.name.lower().startswith(".env.")
        )
    ]
    assert not leaked_sensitive, f"Sensitive or temporary files leaked into built output: {leaked_sensitive}"


# ==============================================================================
# 4. .github/workflows/docs-publish.yml Security & Deployment Tests
# ==============================================================================


def test_docs_publish_workflow_triggers_permissions_build_and_sftp_deploy() -> None:
    """Verify docs-publish.yml triggers, SHA pinning, least-privilege permissions, artifact flags, and SFTP steps."""
    assert WORKFLOW_PATH.is_file(), ".github/workflows/docs-publish.yml must exist"
    raw_yaml = WORKFLOW_PATH.read_text(encoding="utf-8")
    data = yaml.safe_load(raw_yaml)
    assert isinstance(data, dict)

    assert data.get("permissions") == {"contents": "read"}

    triggers = data.get("on") if "on" in data else data.get(True)
    assert isinstance(triggers, dict)
    assert triggers["push"]["branches"] == ["main"]
    assert triggers["pull_request"]["branches"] == ["main"]
    assert triggers["push"]["paths"] == triggers["pull_request"]["paths"]
    assert "overrides/**" in triggers["push"]["paths"]
    for required_path in (
        "docs/**",
        "mkdocs.yml",
        "mkdocs.fr.yml",
        "README.md",
        "README.fr.md",
        "CHANGELOG.md",
        "requirements-docs.txt",
        ".vale.ini",
        ".markdownlint.json",
        "scripts/mkdocs_hooks.py",
        "scripts/build_versioned_docs.py",
        ".github/workflows/docs-ci.yml",
        ".github/workflows/docs-publish.yml",
        "tests/test_diataxis_documentation.py",
        "tests/test_mkdocs_publishing.py",
    ):
        assert required_path in triggers["push"]["paths"]

    assert triggers["release"] == {"types": ["published"]}
    deploy_input = triggers["workflow_dispatch"]["inputs"]["deploy"]
    assert deploy_input["type"] == "boolean"
    assert deploy_input["default"] is True

    concurrency = data.get("concurrency", {})
    assert "docs-publish-" in str(concurrency.get("group", ""))
    assert "github.ref" in str(concurrency.get("group", ""))
    assert "pull_request" in str(concurrency.get("cancel-in-progress", ""))

    jobs = data.get("jobs", {})
    assert "verify-and-build" in jobs
    assert "deploy-ionos" in jobs

    # Global supply-chain & injection checks across every job and step
    for job_name, job_cfg in jobs.items():
        if isinstance(job_cfg.get("if"), str):
            assert "secrets." not in job_cfg["if"], f"{job_name}.if must not reference secrets."
        for idx, step in enumerate(_collect_workflow_steps(job_cfg)):
            uses_val = step.get("uses")
            if isinstance(uses_val, str):
                assert "@" in uses_val, f"{job_name} step #{idx} must pin action to SHA: {uses_val}"
                sha = uses_val.split("@", 1)[1]
                assert SHA40_RE.fullmatch(sha), (
                    f"{job_name} step #{idx} must use 40-char SHA, got '{uses_val}'"
                )
            if_val = step.get("if")
            if isinstance(if_val, str):
                assert "secrets." not in if_val, f"{job_name} step #{idx} must not use secrets. in if:"
            run_val = step.get("run")
            if isinstance(run_val, str):
                assert "${{" not in run_val, (
                    f"{job_name} step #{idx} must pass GitHub expressions via env:, never ${{ in run:"
                )

    # Job 1: verify-and-build
    build_job = jobs["verify-and-build"]
    assert build_job.get("runs-on") == "ubuntu-latest"
    assert isinstance(build_job.get("timeout-minutes"), int) and build_job["timeout-minutes"] <= 15

    build_steps = _collect_workflow_steps(build_job)
    checkout_steps = [s for s in build_steps if str(s.get("uses", "")).startswith("actions/checkout@")]
    assert len(checkout_steps) == 1
    assert checkout_steps[0].get("with", {}).get("fetch-depth") == 0

    python_steps = [s for s in build_steps if str(s.get("uses", "")).startswith("actions/setup-python@")]
    assert len(python_steps) == 1
    python_with = python_steps[0].get("with", {})
    assert python_with.get("python-version") == "3.12"
    assert python_with.get("cache") == "pip"
    assert python_with.get("cache-dependency-path") == "requirements-docs.txt"

    build_run_script = "\n".join(str(s.get("run", "")) for s in build_steps)
    assert "requirements-docs.txt" in build_run_script
    assert "tests/test_diataxis_documentation.py" in build_run_script
    assert "tests/test_mkdocs_publishing.py" in build_run_script
    assert "scripts/build_versioned_docs.py" in build_run_script
    assert "origin/main" in build_run_script
    assert "WORKTREE" in build_run_script
    assert "site_dist/versions.json" in build_run_script
    assert "site_dist/.htaccess" in build_run_script
    assert "site_dist/fr/index.html" in build_run_script
    assert "site_dist/main/fr/index.html" in build_run_script
    assert "site_dist/main/versions.json" in build_run_script

    upload_steps = [s for s in build_steps if str(s.get("uses", "")).startswith("actions/upload-artifact@")]
    assert len(upload_steps) == 1
    upload_with = upload_steps[0].get("with", {})
    assert upload_with.get("name") == "mkdocs-site-dist"
    assert upload_with.get("path") == "site_dist/"
    assert upload_with.get("include-hidden-files") is True
    assert upload_with.get("retention-days") == 7

    # Job 2: deploy-ionos
    deploy_job = jobs["deploy-ionos"]
    assert deploy_job.get("needs") == "verify-and-build"
    assert deploy_job.get("runs-on") == "ubuntu-latest"
    assert isinstance(deploy_job.get("timeout-minutes"), int) and deploy_job["timeout-minutes"] <= 15

    deploy_if = str(deploy_job.get("if", ""))
    assert "github.event_name == 'release'" in deploy_if
    assert "refs/heads/main" in deploy_if
    assert "inputs.deploy == true" in deploy_if

    deploy_steps = _collect_workflow_steps(deploy_job)
    assert not any("actions/checkout" in str(s.get("uses", "")) for s in deploy_steps)

    download_steps = [s for s in deploy_steps if str(s.get("uses", "")).startswith("actions/download-artifact@")]
    assert len(download_steps) == 1
    assert download_steps[0].get("with", {}).get("name") == "mkdocs-site-dist"
    assert download_steps[0].get("with", {}).get("path") == "."

    sftp_steps = [s for s in deploy_steps if str(s.get("uses", "")).startswith("wlixcc/SFTP-Deploy-Action@")]
    assert len(sftp_steps) == 2, "Expected site upload step plus explicit .htaccess upload step"

    local_paths = [step.get("with", {}).get("local_path") for step in sftp_steps]
    assert "./" in local_paths
    assert ".htaccess" in local_paths

    for step in sftp_steps:
        step_with = step.get("with", {})
        assert step_with.get("sftp_only") is True
        assert step_with.get("server") == "${{ secrets.IONOS_FTP_SERVER }}"
        assert step_with.get("username") == "${{ secrets.IONOS_FTP_USERNAME }}"
        assert step_with.get("password") == "${{ secrets.IONOS_FTP_PASSWORD }}"
        assert step_with.get("port") == "${{ secrets.IONOS_FTP_PORT || '22' }}"
        assert step_with.get("remote_path") == "${{ secrets.IONOS_REMOTE_PATH }}/"

    deploy_run_script = "\n".join(str(s.get("run", "")) for s in deploy_steps)
    assert ".htaccess" in deploy_run_script
    assert "versions.json" in deploy_run_script
    assert "https://filecleaner.lightpath.fr/versions.json" in deploy_run_script
    assert "https://filecleaner.lightpath.fr/latest/" in deploy_run_script
    assert "https://filecleaner.lightpath.fr/main/" in deploy_run_script
    assert "https://filecleaner.lightpath.fr/main/fr/" in deploy_run_script
    assert "https://filecleaner.lightpath.fr/fr/" in deploy_run_script

    for unsafe_pattern in (
        "chmod 777",
        "chmod -R 777",
        "chmod a+rwx",
        "sudo",
        "eval ",
        "curl -s | bash",
        "wget -O- | sh",
    ):
        assert unsafe_pattern not in raw_yaml, f"Unsafe shell pattern found in workflow: {unsafe_pattern}"


# ==============================================================================
# 5. Requirements, .gitignore, and Portal Link Consistency
# ==============================================================================


def test_gitignore_and_requirements_docs_configuration() -> None:
    """Verify .gitignore excludes site outputs/caches and requirements-docs.txt pins MkDocs Material."""
    gitignore_lines = {
        line.strip()
        for line in GITIGNORE_PATH.read_text(encoding="utf-8").splitlines()
        if line.strip() and not line.strip().startswith("#")
    }
    for entry in ("site/", "site_dist/", ".pytest_cache/", "__pycache__/", "*.pyc"):
        assert entry in gitignore_lines, f".gitignore must exclude '{entry}'"

    assert REQUIREMENTS_DOCS_PATH.is_file(), "requirements-docs.txt must exist"
    reqs = REQUIREMENTS_DOCS_PATH.read_text(encoding="utf-8")
    assert "mkdocs>=" in reqs
    assert "mkdocs-material>=" in reqs
    assert "pymdown-extensions>=" in reqs

    for doc_path in (REPO_ROOT / "README.md", REPO_ROOT / "README.fr.md"):
        assert "https://filecleaner.lightpath.fr" in doc_path.read_text(encoding="utf-8")
