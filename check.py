#!/usr/bin/env python3
"""Checks the asset listings in listings/: the rules every listing has to pass.

    python3 check.py            check every listing (CI runs this on each pull request)
    python3 check.py <slug>...  check only these

It fails naming the file and the field. acrogame.dev's build imports this file (load_all) to read
the listings, so the store and this check always agree. Only the standard library is used.
"""
from __future__ import annotations

import json
import re
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent
LISTINGS = ROOT / "listings"

# Paid listings are planned: a listing may carry price_usd, but checkout doesn't exist yet, so
# the build refuses anything above 0 until PAID_LISTINGS is turned on.
PAID_LISTINGS = False

ASSET_CATEGORIES = {
    "3d-models": "3D models",
    "2d-art": "2D art & sprites",
    "materials": "Materials & textures",
    "audio": "Audio & music",
    "vfx": "VFX & particles",
    "ui": "UI",
    "scripts": "Scripts & systems",
    "templates": "Templates & projects",
    "tools": "Tools & plugins",
}
SLUG = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
VERSION = re.compile(r"^\d+(\.\d+){0,2}([-+][0-9A-Za-z.-]+)?$")
IMAGE_TYPES = {".jpg", ".jpeg", ".png", ".webp", ".gif", ".svg"}

# What a files/ folder may hold: no programs, nothing huge.
MAX_DOWNLOAD_BYTES = 100 * 1024 * 1024
MAX_IMAGE_BYTES = 5 * 1024 * 1024
BLOCKED_TYPES = {".exe", ".dll", ".so", ".dylib", ".app", ".bat", ".cmd", ".ps1", ".sh", ".msi", ".pkg", ".dmg", ".jar", ".com", ".scr"}


class Invalid(Exception):
    pass


# ---------------------------------------------------------------------------------------------
# Loading and checking listings


def need(data: dict, key: str, kind, where: str, optional: bool = False):
    if key not in data:
        if optional:
            return None
        raise Invalid(f"{where}: missing '{key}'")
    value = data[key]
    if not isinstance(value, kind):
        name = kind.__name__ if isinstance(kind, type) else " or ".join(k.__name__ for k in kind)
        raise Invalid(f"{where}: '{key}' should be a {name}")
    if isinstance(value, str) and not value.strip():
        raise Invalid(f"{where}: '{key}' is empty")
    return value


def check_url(value: str, where: str, key: str) -> str:
    if not re.match(r"^https://[^\s\"<>]+$", value):
        raise Invalid(f"{where}: '{key}' should be an https:// URL")
    return value


def check_person(data: dict, key: str, where: str) -> dict:
    person = need(data, key, dict, where)
    name = need(person, "name", str, f"{where} {key}")
    url = need(person, "url", str, f"{where} {key}", optional=True)
    return {"name": name, "url": check_url(url, where, f"{key}.url") if url else None}


def check_date(value: str, where: str, key: str) -> str:
    try:
        date.fromisoformat(value)
    except ValueError:
        raise Invalid(f"{where}: '{key}' should be a date like 2026-12-11") from None
    return value


def check_images(folder: Path, data: dict, where: str) -> list[str]:
    images = need(data, "images", list, where, optional=True) or []
    for name in images:
        if not isinstance(name, str) or "/" in name or name.startswith("."):
            raise Invalid(f"{where}: images should be file names beside the JSON")
        if Path(name).suffix.lower() not in IMAGE_TYPES:
            raise Invalid(f"{where}: {name} isn't an image ({', '.join(sorted(IMAGE_TYPES))})")
        if not (folder / name).is_file():
            raise Invalid(f"{where}: image {name} isn't in {folder.name}/")
    return images


def check_links(data: dict, where: str) -> list[dict]:
    links = need(data, "links", list, where, optional=True) or []
    out = []
    for i, link in enumerate(links):
        if not isinstance(link, dict):
            raise Invalid(f"{where}: links[{i}] should be {{\"label\": ..., \"url\": ...}}")
        out.append({"label": need(link, "label", str, f"{where} links[{i}]"),
                    "url": check_url(need(link, "url", str, f"{where} links[{i}]"), where, f"links[{i}].url")})
    return out


def check_price(data: dict, where: str) -> int:
    price = need(data, "price_usd", (int, float), where, optional=True) or 0
    if price < 0:
        raise Invalid(f"{where}: 'price_usd' can't be negative")
    if price and not PAID_LISTINGS:
        raise Invalid(f"{where}: paid listings aren't open yet; leave out 'price_usd' (or set it to 0)")
    return price


def load_asset(folder: Path) -> dict:
    where = f"listings/{folder.name}/asset.json"
    if not SLUG.match(folder.name):
        raise Invalid(f"listings/{folder.name}: folder names are lowercase words joined by hyphens")
    try:
        data = json.loads((folder / "asset.json").read_text())
    except json.JSONDecodeError as e:
        raise Invalid(f"{where}: not valid JSON ({e})") from None
    category = need(data, "category", str, where)
    if category not in ASSET_CATEGORIES:
        raise Invalid(f"{where}: category should be one of {', '.join(ASSET_CATEGORIES)}")
    version = need(data, "version", str, where)
    if not VERSION.match(version):
        raise Invalid(f"{where}: version should look like 1.0 or 1.2.3")
    tags = need(data, "tags", list, where, optional=True) or []
    if not all(isinstance(t, str) and t.strip() for t in tags):
        raise Invalid(f"{where}: tags should be words")

    download = need(data, "download", str, where, optional=True)
    files = folder / "files"
    if download and files.is_dir():
        raise Invalid(f"{where}: give either 'download' or a files/ folder, not both")
    if not download and not files.is_dir():
        raise Invalid(f"{where}: needs a 'download' URL or a files/ folder to package")
    if download:
        check_url(download, where, "download")

    source = need(data, "source", str, where, optional=True)
    return {
        "slug": folder.name,
        "folder": folder,
        "name": need(data, "name", str, where),
        "summary": need(data, "summary", str, where),
        "description": need(data, "description", str, where),
        "category": category,
        "tags": [t.strip().lower() for t in tags],
        "author": check_person(data, "author", where),
        "license": need(data, "license", str, where),
        "license_url": check_url(u, where, "license_url") if (u := need(data, "license_url", str, where, optional=True)) else None,
        "version": version,
        "acro": need(data, "acro", str, where),
        "updated": check_date(need(data, "updated", str, where), where, "updated"),
        "price_usd": check_price(data, where),
        "download": download,
        "source": check_url(source, where, "source") if source else None,
        "links": check_links(data, where),
        "images": check_images(folder, data, where),
        "featured": bool(need(data, "featured", bool, where, optional=True)),
    }


def check_files(asset: dict) -> None:
    """The files/ folder: something in it, no programs or links, not too big."""
    files = asset["folder"] / "files"
    where = f"listings/{asset['slug']}/files"
    for name in asset["images"]:
        if (asset["folder"] / name).stat().st_size > MAX_IMAGE_BYTES:
            raise Invalid(f"listings/{asset['slug']}/{name}: images can be at most {MAX_IMAGE_BYTES // 2**20} MB")
    if not files.is_dir():
        return
    total = 0
    paths = [p for p in files.rglob("*") if p.name != ".DS_Store"]
    for p in paths:
        rel = p.relative_to(files).as_posix()
        if p.is_symlink():
            raise Invalid(f"{where}/{rel}: links aren't allowed")
        if p.is_file():
            if p.suffix.lower() in BLOCKED_TYPES:
                raise Invalid(f"{where}/{rel}: programs and scripts to run ({p.suffix}) aren't allowed")
            total += p.stat().st_size
    if not any(p.is_file() for p in paths):
        raise Invalid(f"{where}/ is empty")
    if total > MAX_DOWNLOAD_BYTES:
        raise Invalid(f"{where}/ is {total / 2**20:.0f} MB; host it elsewhere and give a 'download' URL "
                      f"(at most {MAX_DOWNLOAD_BYTES // 2**20} MB here)")


def load_all(root: Path = LISTINGS, only: list[str] | None = None) -> list[dict]:
    """Every listing, checked, in folder order. Raises Invalid on the first problem."""
    folders = sorted(d for d in root.iterdir() if d.is_dir() and not d.name.startswith("."))
    if only:
        missing = set(only) - {d.name for d in folders}
        if missing:
            raise Invalid(f"no listing named {', '.join(sorted(missing))}")
        folders = [d for d in folders if d.name in only]
    assets = []
    for d in folders:
        if not (d / "asset.json").is_file():
            raise Invalid(f"listings/{d.name}: needs an asset.json")
        asset = load_asset(d)
        check_files(asset)
        assets.append(asset)
    return assets


def main() -> int:
    try:
        assets = load_all(only=sys.argv[1:] or None)
    except Invalid as e:
        print(f"error: {e}", file=sys.stderr)
        return 1
    for a in assets:
        print(f"ok  {a['slug']}  ({a['category']}, {a['license']})")
    print(f"{len(assets)} listing{'s' if len(assets) != 1 else ''} pass")
    return 0


if __name__ == "__main__":
    sys.exit(main())
