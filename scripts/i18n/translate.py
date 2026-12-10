#!/usr/bin/env python3
"""Draft translations for the docs site using an OpenAI-compatible endpoint.

The script protects code fences, inline code, URLs and HTML tags with
placeholders, sends only prose, and restores the protected spans afterwards.
Review the output before merging; `status.py --update` records the source hash
only after review.

Environment:
    OJU_TRANSLATE_API_KEY   API key (required unless --dry-run)
    OJU_TRANSLATE_BASE_URL  default: https://api.openai.com/v1
    OJU_TRANSLATE_MODEL     default: gpt-4o-mini

Usage:
    python3 scripts/i18n/translate.py --locale en
    python3 scripts/i18n/translate.py --locale zh-cn --path user-guide/events.md
    python3 scripts/i18n/translate.py --locale en --dry-run
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DOCS = ROOT / "website/src/content/docs"
GLOSSARY = ROOT / "website/i18n/glossary.json"
LOCALES = {"en": "English", "zh-cn": "Simplified Chinese (zh-CN)"}

FRONTMATTER = re.compile(r"^---\n(.*?)\n---\n", re.S)
FENCE = re.compile(r"(^```.*?^```|^~~~.*?^~~~)", re.M | re.S)
INLINE_CODE = re.compile(r"`[^`\n]+`")
URL_TARGET = re.compile(r"\]\(([^)\s]+)(\s+\"[^\"]*\")?\)")
BARE_URL = re.compile(r"https?://[^\s)>\]]+")


def protect(text: str, store: list[str]) -> str:
    def keep(value: str) -> str:
        store.append(value)
        return f"⟦{len(store) - 1}⟧"

    text = FENCE.sub(lambda m: keep(m.group(0)), text)
    text = INLINE_CODE.sub(lambda m: keep(m.group(0)), text)

    def keep_url(match: re.Match[str]) -> str:
        store.append(match.group(1) + (match.group(2) or ""))
        return f"](⟦{len(store) - 1}⟧)"

    text = URL_TARGET.sub(keep_url, text)
    text = BARE_URL.sub(lambda m: keep(m.group(0)), text)
    return text


def restore(text: str, store: list[str]) -> str:
    def put(match: re.Match[str]) -> str:
        index = int(match.group(1))
        return store[index] if 0 <= index < len(store) else match.group(0)

    return re.sub(r"⟦(\d+)⟧", put, text)


def parse_frontmatter(raw: str) -> tuple[dict, str]:
    match = FRONTMATTER.match(raw)
    if not match:
        return {}, raw
    data: dict[str, str] = {}
    for line in match.group(1).splitlines():
        if ":" in line and not line.startswith(" "):
            key, value = line.split(":", 1)
            data[key.strip()] = value.strip().strip('"')
    return data, raw[match.end():]


def source_pages(only: str | None) -> list[Path]:
    pages = []
    for path in sorted(DOCS.rglob("*.md")):
        relative = path.relative_to(DOCS)
        if relative.parts[0] in LOCALES:
            continue
        if only and relative.as_posix() != only:
            continue
        pages.append(relative)
    return pages


def glossary_prompt(locale: str) -> str:
    data = json.loads(GLOSSARY.read_text())
    terms = "\n".join(
        f"- {item['pt']} => {item[locale]}" for item in data["terms"]
    )
    keep = ", ".join(data["do_not_translate"])
    return (
        "Use this terminology consistently:\n"
        f"{terms}\n\n"
        "Never translate these names: " + keep + ".\n"
    )


def call_model(payload: dict) -> dict:
    key = os.environ.get("OJU_TRANSLATE_API_KEY")
    if not key:
        raise SystemExit("defina OJU_TRANSLATE_API_KEY")
    base = os.environ.get("OJU_TRANSLATE_BASE_URL", "https://api.openai.com/v1")
    body = json.dumps(payload).encode()
    request = urllib.request.Request(
        f"{base.rstrip('/')}/chat/completions",
        data=body,
        headers={
            "Authorization": f"Bearer {key}",
            "Content-Type": "application/json",
        },
        method="POST",
    )
    for attempt in range(1, 5):
        try:
            with urllib.request.urlopen(request, timeout=180) as response:
                return json.loads(response.read())
        except urllib.error.HTTPError as exc:
            detail = exc.read().decode(errors="replace")[:500]
            if exc.code in {429, 500, 502, 503, 504} and attempt < 4:
                time.sleep(2**attempt)
                continue
            raise SystemExit(f"API {exc.code}: {detail}") from exc
    raise SystemExit("falha na API após retentativas")


def translate_page(relative: Path, locale: str, dry_run: bool) -> None:
    source_path = DOCS / relative
    raw = source_path.read_text()
    front, body = parse_frontmatter(raw)
    store: list[str] = []
    protected = protect(body, store)
    title = front.get("title", "")
    description = front.get("description", "")

    prompt = {
        "task": "Translate the OpenOju documentation to " + LOCALES[locale] + ".",
        "rules": [
            "Keep the Markdown structure, headings, lists, tables and blockquotes.",
            "Keep placeholders like ⟦0⟧ exactly as they are.",
            "Keep links and image paths unchanged.",
            "Do not translate code, commands, environment variables or product names.",
            "Use a concise technical documentation tone.",
            "Return only JSON with keys: title, description, body.",
        ],
        "glossary": glossary_prompt(locale),
        "title": title,
        "description": description,
        "body": protected,
    }

    if dry_run:
        print(json.dumps(prompt, ensure_ascii=False, indent=2)[:4000])
        return

    model = os.environ.get("OJU_TRANSLATE_MODEL", "gpt-4o-mini")
    response = call_model(
        {
            "model": model,
            "temperature": 0.2,
            "response_format": {"type": "json_object"},
            "messages": [
                {
                    "role": "system",
                    "content": (
                        "You are a professional technical translator. "
                        "Return only valid JSON."
                    ),
                },
                {"role": "user", "content": json.dumps(prompt, ensure_ascii=False)},
            ],
        }
    )
    content = response["choices"][0]["message"]["content"].strip()
    if content.startswith("```"):
        content = re.sub(r"^```(?:json)?\s*|\s*```$", "", content)
    parsed = json.loads(content)
    translated_body = restore(parsed["body"], store)

    target_path = DOCS / locale / relative
    target_path.parent.mkdir(parents=True, exist_ok=True)
    match = FRONTMATTER.match(raw)
    front_lines = []
    for line in (match.group(1) if match else "").splitlines():
        if line.startswith("title:"):
            front_lines.append(
                "title: " + json.dumps(parsed["title"], ensure_ascii=False)
            )
        elif line.startswith("description:"):
            front_lines.append(
                "description: " + json.dumps(parsed["description"], ensure_ascii=False)
            )
        else:
            front_lines.append(line)
    target_path.write_text(
        "---\n" + "\n".join(front_lines) + "\n---\n" + translated_body,
        encoding="utf-8",
    )
    print(f"criado {target_path.relative_to(ROOT)}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Rascunhos de tradução do site")
    parser.add_argument("--locale", choices=sorted(LOCALES), required=True)
    parser.add_argument("--path", help="traduz apenas um caminho relativo")
    parser.add_argument("--force", action="store_true", help="sobrescreve existentes")
    parser.add_argument("--dry-run", action="store_true", help="imprime o prompt")
    args = parser.parse_args(argv)

    pages = source_pages(args.path)
    if not pages:
        raise SystemExit("nenhuma página encontrada")

    for relative in pages:
        target = DOCS / args.locale / relative
        if target.exists() and not args.force:
            print(f"pulado {relative} (já existe; use --force)")
            continue
        translate_page(relative, args.locale, args.dry_run)
    return 0


if __name__ == "__main__":
    sys.exit(main())
