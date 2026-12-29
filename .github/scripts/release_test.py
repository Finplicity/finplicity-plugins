"""Tests for release(): archives, review notes, withdrawal and the index's latest version."""

import hashlib
import json

import pytest

from release import release

RELEASED = "2026-12-21"
DESCRIPTION = {
    "title": "Sums",
    "summary": "Adds two numbers.",
    "authors": ["A. Author"],
    "categories": ["maths"],
    "min_app_version": "0.2.11",
    "functions": ["add"],
}


def _plugin(repo_root, name, version):
    """Write a plugin folder holding plugin.json and main.py under repo_root."""
    folder = repo_root / name
    folder.mkdir(parents=True)
    manifest = {"name": name, "version": version, "license": "MIT", **DESCRIPTION}
    (folder / "plugin.json").write_text(json.dumps(manifest), encoding="utf-8")
    (folder / "main.py").write_text("def add(a, b):\n    return a + b\n", encoding="utf-8")


def _entry(name, version, withdrawn=False):
    """An index entry for a version published before this release."""
    return {
        "released": "2026-01-01",
        "archive": f"archives/{name}-{version}.zip",
        "sha256": "0" * 64,
        "max": True,
        "review": f"reviews/{name}-{version}.md",
        "withdrawn": withdrawn,
        **DESCRIPTION,
    }


def _site(tmp_path, plugins):
    """Write site_root/index.json holding the given plugins mapping."""
    site_root = tmp_path / "site"
    site_root.mkdir()
    index = {"format": 1, "plugins": plugins}
    (site_root / "index.json").write_text(json.dumps(index, indent=2) + "\n", encoding="utf-8")
    return site_root


def _withdraw(repo_root, *pairs):
    """Write repo_root/withdrawn.json listing each (name, version) pair."""
    entries = [{"name": name, "version": version, "reason": "Broken."} for name, version in pairs]
    (repo_root / "withdrawn.json").write_text(json.dumps(entries), encoding="utf-8")


def _index(site_root):
    return json.loads((site_root / "index.json").read_text(encoding="utf-8"))


def _snapshot(root):
    """Map every file under root to its bytes."""
    return {path.relative_to(root).as_posix(): path.read_bytes() for path in root.rglob("*") if path.is_file()}


def test_archive_sha256_equals_written_archive(tmp_path):
    repo_root = tmp_path / "repo"
    _plugin(repo_root, "alpha", "0.1.0")
    site_root = _site(tmp_path, {})

    release(repo_root, site_root, RELEASED, {"alpha": "Reviewed."})

    entry = _index(site_root)["plugins"]["alpha"]["versions"]["0.1.0"]
    written = (site_root / entry["archive"]).read_bytes()
    assert entry["sha256"] == hashlib.sha256(written).hexdigest()


def test_new_version_repeats_the_manifests_description(tmp_path):
    repo_root = tmp_path / "repo"
    _plugin(repo_root, "alpha", "0.1.0")
    site_root = _site(tmp_path, {})

    release(repo_root, site_root, RELEASED, {"alpha": "Reviewed."})

    entry = _index(site_root)["plugins"]["alpha"]["versions"]["0.1.0"]
    assert {key: entry[key] for key in DESCRIPTION} == DESCRIPTION


def test_published_version_without_a_description_gets_its_archives(tmp_path):
    repo_root = tmp_path / "repo"
    _plugin(repo_root, "alpha", "0.1.0")
    site_root = _site(tmp_path, {})
    release(repo_root, site_root, RELEASED, {"alpha": "Reviewed."})
    index = _index(site_root)
    described = json.loads(json.dumps(index))
    for key in DESCRIPTION:
        del index["plugins"]["alpha"]["versions"]["0.1.0"][key]
    (site_root / "index.json").write_text(json.dumps(index), encoding="utf-8")

    release(repo_root, site_root, RELEASED, {})

    assert _index(site_root) == described


def test_folder_without_plugin_json_is_not_released(tmp_path):
    repo_root = tmp_path / "repo"
    _plugin(repo_root, "alpha", "0.1.0")
    (repo_root / "docs").mkdir()
    (repo_root / "docs" / "guide.md").write_text("# Guide\n", encoding="utf-8")
    site_root = _site(tmp_path, {})

    release(repo_root, site_root, RELEASED, {"alpha": "Reviewed."})

    assert set(_index(site_root)["plugins"]) == {"alpha"}


def test_existing_archive_raises_and_leaves_site_unchanged(tmp_path):
    repo_root = tmp_path / "repo"
    _plugin(repo_root, "alpha", "0.1.0")
    _plugin(repo_root, "zeta", "0.1.0")
    site_root = _site(tmp_path, {})
    (site_root / "archives").mkdir()
    (site_root / "archives" / "zeta-0.1.0.zip").write_bytes(b"already published")
    before = _snapshot(site_root)

    with pytest.raises(FileExistsError):
        release(repo_root, site_root, RELEASED, {"alpha": "Reviewed.", "zeta": "Reviewed."})

    assert _snapshot(site_root) == before


def test_withdrawn_json_entry_gets_withdrawn_true(tmp_path):
    repo_root = tmp_path / "repo"
    _plugin(repo_root, "alpha", "0.1.1")
    _withdraw(repo_root, ("alpha", "0.1.0"))
    site_root = _site(tmp_path, {"alpha": {"latest": "0.1.0", "versions": {"0.1.0": _entry("alpha", "0.1.0")}}})

    release(repo_root, site_root, RELEASED, {"alpha": "Reviewed."})

    assert _index(site_root)["plugins"]["alpha"]["versions"]["0.1.0"]["withdrawn"] is True
    assert _index(site_root)["plugins"]["alpha"]["versions"]["0.1.0"]["reason"] == "Broken."


def test_latest_skips_withdrawn_older_version_for_new_release(tmp_path):
    repo_root = tmp_path / "repo"
    _plugin(repo_root, "alpha", "0.1.1")
    _withdraw(repo_root, ("alpha", "0.1.0"))
    site_root = _site(tmp_path, {"alpha": {"latest": "0.1.0", "versions": {"0.1.0": _entry("alpha", "0.1.0")}}})

    release(repo_root, site_root, RELEASED, {"alpha": "Reviewed."})

    assert _index(site_root)["plugins"]["alpha"]["latest"] == "0.1.1"


def test_latest_skips_withdrawn_newest_version(tmp_path):
    repo_root = tmp_path / "repo"
    _plugin(repo_root, "alpha", "0.1.1")
    _withdraw(repo_root, ("alpha", "0.1.1"))
    versions = {"0.1.0": _entry("alpha", "0.1.0"), "0.1.1": _entry("alpha", "0.1.1")}
    site_root = _site(tmp_path, {"alpha": {"latest": "0.1.1", "versions": versions}})

    release(repo_root, site_root, RELEASED, {})

    assert _index(site_root)["plugins"]["alpha"]["latest"] == "0.1.0"


def test_latest_orders_by_version_not_text(tmp_path):
    repo_root = tmp_path / "repo"
    _plugin(repo_root, "alpha", "0.10.0")
    site_root = _site(tmp_path, {"alpha": {"latest": "0.9.0", "versions": {"0.9.0": _entry("alpha", "0.9.0")}}})

    release(repo_root, site_root, RELEASED, {"alpha": "Reviewed."})

    assert _index(site_root)["plugins"]["alpha"]["latest"] == "0.10.0"


def test_latest_is_null_when_every_version_is_withdrawn(tmp_path):
    repo_root = tmp_path / "repo"
    _plugin(repo_root, "alpha", "0.1.0")
    _withdraw(repo_root, ("alpha", "0.1.0"))
    site_root = _site(tmp_path, {"alpha": {"latest": "0.1.0", "versions": {"0.1.0": _entry("alpha", "0.1.0")}}})

    release(repo_root, site_root, RELEASED, {})

    assert _index(site_root)["plugins"]["alpha"]["latest"] is None


def test_unchanged_plugin_gains_no_new_entry(tmp_path):
    repo_root = tmp_path / "repo"
    _plugin(repo_root, "alpha", "0.1.0")
    versions = {"0.1.0": _entry("alpha", "0.1.0")}
    site_root = _site(tmp_path, {"alpha": {"latest": "0.1.0", "versions": versions}})

    release(repo_root, site_root, RELEASED, {"alpha": "Reviewed."})

    assert _index(site_root)["plugins"]["alpha"]["versions"] == versions
