#!/usr/bin/env python3
"""Report translation coverage for the docs site.

Compares each Portuguese source page with its `en/` and `zh-cn/` counterparts
and with a manifest of source hashes captured after review.

Usage:
    python3 scripts/i18n/status.py            # report; exit 1 if pending
    python3 scripts/i18n/status.py --update   # record current hashes
    python3 scripts/i18n/status.py --json     # machine-readable output
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DOCS = ROOT / "website/src/content/docs"
MANIFEST = ROOT / "website/i18n/status.json"
LOCALES = ("en", "zh-cn")


def source_pages() -> list[Path]:
    pages = []
    for pattern in ("*.md", "*.mdx"):
        for path in sorted(DOCS.rglob(pattern)):
            relative = path.relative_to(DOCS)
            if relative.parts[0] in LOCALES:
                continue
            pages.append(relative)
    return sorted(set(pages))


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_manifest() -> dict:
    if not MANIFEST.exists():
        return {}
    return json.loads(MANIFEST.read_text())


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Cobertura de tradução do site")
    parser.add_argument("--update", action="store_true", help="grava os hashes atuais")
    parser.add_argument("--json", action="store_true", help="saída JSON")
    args = parser.parse_args(argv)

    manifest = load_manifest()
    pages = source_pages()
    report = {"missing": [], "stale": [], "ok": [], "orphan": []}

    for relative in pages:
        source = DOCS / relative
        source_hash = digest(source)
        for locale in LOCALES:
            target = DOCS / locale / relative
            entry = manifest.get(locale, {}).get(relative.as_posix())
            if not target.exists():
                report["missing"].append(f"{locale}:{relative}")
                continue
            if args.update:
                manifest.setdefault(locale, {})[relative.as_posix()] = source_hash
                report["ok"].append(f"{locale}:{relative}")
            elif entry is None:
                report["stale"].append(f"{locale}:{relative}")
            elif entry != source_hash:
                report["stale"].append(f"{locale}:{relative}")
            else:
                report["ok"].append(f"{locale}:{relative}")

    # Targets without a source are leftovers from renamed/deleted pages.
    for locale in LOCALES:
        locale_root = DOCS / locale
        if not locale_root.exists():
            continue
        for pattern in ("*.md", "*.mdx"):
            for target in sorted(locale_root.rglob(pattern)):
                relative = target.relative_to(locale_root)
                if not (DOCS / relative).exists():
                    report["orphan"].append(f"{locale}:{relative}")

    if args.update:
        MANIFEST.parent.mkdir(parents=True, exist_ok=True)
        MANIFEST.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n")

    if args.json:
        print(json.dumps(report, indent=2, ensure_ascii=False))
    else:
        expected = len(pages) * len(LOCALES)
        print(f"páginas PT: {len(pages)} | traduções esperadas: {expected}")
        print(f"ok: {len(report['ok'])}")
        if report["missing"]:
            print(f"faltando ({len(report['missing'])}):")
            for item in report["missing"]:
                print(f"  - {item}")
        if report["stale"]:
            print(f"desatualizadas ({len(report['stale'])}):")
            for item in report["stale"]:
                print(f"  - {item}")
        if report["orphan"]:
            print(f"órfãs ({len(report['orphan'])}):")
            for item in report["orphan"]:
                print(f"  - {item}")
        if args.update:
            print(f"manifesto atualizado em {MANIFEST.relative_to(ROOT)}")

    pending = len(report["missing"]) + len(report["stale"]) + len(report["orphan"])
    return 0 if pending == 0 or args.update else 1


if __name__ == "__main__":
    sys.exit(main())
