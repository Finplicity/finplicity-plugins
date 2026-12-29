"""Publish merged plugins and withdrawals from a main checkout to a gh-pages checkout."""

import hashlib
import json
import zipfile
from pathlib import Path

from packaging.version import Version


# The plugin.json keys the index repeats for each version, so the app can list and search plugins from the index alone.
DESCRIBED = ("title", "summary", "authors", "categories", "min_app_version", "functions")


def _described(manifest):
    """Return the manifest's DESCRIBED keys."""
    return {key: manifest[key] for key in DESCRIBED}


def _archived_manifest(archive_path):
    """Return the plugin.json a published archive holds."""
    with zipfile.ZipFile(archive_path) as archive:
        (member,) = [name for name in archive.namelist() if name.count("/") == 1 and name.endswith("/plugin.json")]
        return json.loads(archive.read(member))


def _plugin_folders(repo_root):
    """Return each top-level folder of repo_root that holds plugin.json, sorted by name."""
    return sorted(
        path for path in repo_root.iterdir()
        if path.is_dir() and not path.name.startswith(".") and (path / "plugin.json").is_file()
    )


def _archive_files(folder):
    """Return every file under folder, sorted, leaving out __pycache__ folders and .pyc files."""
    return sorted(
        path for path in folder.rglob("*")
        if path.is_file()
        and path.suffix != ".pyc"
        and "__pycache__" not in path.relative_to(folder).parts
    )


def _write_archive(folder, name, archive_path):
    """Zip folder's files under the root name into archive_path and return the zip's SHA-256 hex digest."""
    with zipfile.ZipFile(archive_path, "x", zipfile.ZIP_DEFLATED) as archive:
        for path in _archive_files(folder):
            archive.write(path, f"{name}/{path.relative_to(folder).as_posix()}")
    return hashlib.sha256(archive_path.read_bytes()).hexdigest()


def release(repo_root, site_root, released, notes):
    """Publish each new plugin version and each withdrawal into site_root's archives, reviews and index.json.

    Args:
        repo_root: Path of a checkout of main.
        site_root: Path of a checkout of gh-pages holding index.json.
        released: The release date as YYYY-MM-DD.
        notes: Maps a plugin name to the Markdown review notes for its new version.

    Raises:
        FileExistsError: A new version's archive already exists; nothing is written.
    """
    repo_root = Path(repo_root)
    site_root = Path(site_root)
    index_path = site_root / "index.json"
    index = json.loads(index_path.read_text(encoding="utf-8"))
    plugins = index["plugins"]

    new_versions = []
    for folder in _plugin_folders(repo_root):
        manifest = json.loads((folder / "plugin.json").read_text(encoding="utf-8"))
        name, version = manifest["name"], manifest["version"]
        if version not in plugins.get(name, {"versions": {}})["versions"]:
            new_versions.append((folder, manifest))

    for _, manifest in new_versions:
        name, version = manifest["name"], manifest["version"]
        archive_path = site_root / "archives" / f"{name}-{version}.zip"
        if archive_path.exists():
            raise FileExistsError(f"Archive already exists: {archive_path}")

    for folder, manifest in new_versions:
        name, version = manifest["name"], manifest["version"]
        archive = f"archives/{name}-{version}.zip"
        review = f"reviews/{name}-{version}.md"
        (site_root / "archives").mkdir(exist_ok=True)
        (site_root / "reviews").mkdir(exist_ok=True)
        sha256 = _write_archive(folder, name, site_root / archive)
        (site_root / review).write_text(notes[name], encoding="utf-8")
        plugins.setdefault(name, {"latest": None, "versions": {}})["versions"][version] = {
            "released": released,
            "archive": archive,
            "sha256": sha256,
            "max": True,
            "review": review,
            "withdrawn": False,
            **_described(manifest),
        }

    withdrawn_path = repo_root / "withdrawn.json"
    if withdrawn_path.exists():
        for entry in json.loads(withdrawn_path.read_text(encoding="utf-8")):
            plugins[entry["name"]]["versions"][entry["version"]] |= {"withdrawn": True, "reason": entry["reason"]}

    for plugin in plugins.values():
        for entry in plugin["versions"].values():
            if "title" not in entry:
                entry |= _described(_archived_manifest(site_root / entry["archive"]))
        live = [version for version, entry in plugin["versions"].items() if not entry["withdrawn"]]
        plugin["latest"] = max(live, key=Version, default=None)

    index_path.write_text(json.dumps(index, indent=2) + "\n", encoding="utf-8")
