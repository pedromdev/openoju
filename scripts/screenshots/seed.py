#!/usr/bin/env python3
"""Seed da demo de screenshots.

Cria organização, owner, perfis, clipes sintéticos e eventos revisados.
Só usa mídia gerada por ffmpeg (lavfi) e a instância isolada da demo.
"""

from __future__ import annotations

import http.cookiejar
import json
import mimetypes
import os
import subprocess
import sys
import time
import urllib.error
import urllib.request
import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ENV_FILE = ROOT / ".env.demo"
MEDIA_DIR = Path("/tmp/opencode/openoju-demo")

VIDEOS = [
    ("Portaria.mp4", 60, 280, "140+45*mod(t,14)",
     "between(t,3,7)+between(t,18,22)+between(t,38,42)", "Portaria"),
    ("Garagem.mp4", 45, 430, "820+25*mod(t,10)",
     "between(t,5,9)+between(t,25,29)", "Garagem"),
    ("Corredor.mp4", 30, 300, "200+70*mod(t,9)",
     "between(t,8,12)+between(t,21,25)", "Corredor"),
]

PROFILES = {
    "Portaria": [
        {"x": 0.70, "y": 0.01, "w": 0.29, "h": 0.09},
        {"x": 0.0, "y": 0.90, "w": 0.30, "h": 0.10},
    ],
    "Garagem": [
        {"x": 0.70, "y": 0.01, "w": 0.29, "h": 0.09},
        {"x": 0.0, "y": 0.0, "w": 0.18, "h": 0.12},
    ],
    "Corredor": [
        {"x": 0.70, "y": 0.01, "w": 0.29, "h": 0.09},
        {"x": 0.0, "y": 0.86, "w": 0.24, "h": 0.14},
    ],
}


def load_env(path: Path) -> dict[str, str]:
    values: dict[str, str] = {}
    for line in path.read_text().splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        value = value.strip()
        if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
            value = value[1:-1]
        values[key.strip()] = value
    return values


class Client:
    def __init__(self, base_url: str) -> None:
        self.base_url = base_url.rstrip("/")
        self.jar = http.cookiejar.CookieJar()
        self.opener = urllib.request.build_opener(
            urllib.request.HTTPCookieProcessor(self.jar)
        )

    def request(self, method: str, path: str, data: bytes | None = None, headers: dict | None = None):
        url = path if path.startswith("http") else f"{self.base_url}{path}"
        req = urllib.request.Request(url, method=method, data=data, headers=headers or {})
        try:
            with self.opener.open(req, timeout=180) as response:
                return response.status, dict(response.headers), response.read()
        except urllib.error.HTTPError as exc:
            return exc.code, dict(exc.headers), exc.read()

    def csrf(self, headers: dict) -> dict:
        token = next((c.value for c in self.jar if c.name == "openoju_csrf"), None)
        if token:
            headers["X-CSRF-Token"] = token
        return headers

    def json(self, method: str, path: str, payload: dict | None = None):
        headers = {"Accept": "application/json"}
        data = None
        if payload is not None:
            data = json.dumps(payload).encode()
            headers["Content-Type"] = "application/json"
        status, _, body = self.request(method, path, data, self.csrf(headers))
        try:
            return status, json.loads(body or b"{}")
        except json.JSONDecodeError:
            return status, {"raw": body.decode(errors="replace")}

    def upload(self, path: Path, profile_id: str | None = None):
        boundary = f"----openoju{uuid.uuid4().hex}"
        content_type = mimetypes.guess_type(path.name)[0] or "application/octet-stream"
        parts = []
        if profile_id:
            parts.append(
                (
                    f"--{boundary}\r\n"
                    'Content-Disposition: form-data; name="profile_id"\r\n\r\n'
                    f"{profile_id}\r\n"
                ).encode()
            )
        parts.append(
            (
                f"--{boundary}\r\n"
                f'Content-Disposition: form-data; name="file"; filename="{path.name}"\r\n'
                f"Content-Type: {content_type}\r\n\r\n"
            ).encode()
        )
        tail = f"\r\n--{boundary}--\r\n".encode()
        status, _, body = self.request(
            "POST",
            "/api/v1/orgs/demo/videos/upload",
            b"".join(parts) + path.read_bytes() + tail,
            self.csrf(
                {
                    "Content-Type": f"multipart/form-data; boundary={boundary}",
                    "Accept": "application/json",
                }
            ),
        )
        return status, json.loads(body or b"{}")


def expect(condition: bool, message: str) -> None:
    if not condition:
        raise SystemExit(message)


def wait_health(client: Client) -> None:
    for _ in range(80):
        try:
            status, payload = client.json("GET", "/api/health")
            if status == 200 and payload.get("status") in {"ok", "degraded"}:
                return
        except urllib.error.URLError:
            pass
        time.sleep(3)
    raise SystemExit("API não respondeu")


def wait_job(client: Client, job_id: str) -> dict:
    deadline = time.time() + 900
    while time.time() < deadline:
        status, payload = client.json("GET", f"/api/v1/orgs/demo/jobs/{job_id}")
        expect(status == 200, f"job: {status} {payload}")
        if payload.get("status") == "completed":
            return payload
        if payload.get("status") in {"failed", "canceled"}:
            raise SystemExit(f"job {job_id} terminou como {payload.get('status')}: {payload.get('error')}")
        time.sleep(2)
    raise SystemExit(f"timeout aguardando job {job_id}")


def make_video(name: str, duration: int, y: int, x_expr: str, enable: str) -> Path:
    out = MEDIA_DIR / name
    if out.exists() and out.stat().st_size > 0:
        return out
    MEDIA_DIR.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        [
            "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
            "-f", "lavfi", "-i", f"color=c=0x1b2430:s=1280x720:r=10:d={duration}",
            "-f", "lavfi", "-i", f"color=c=0xe9edf2:s=90x140:r=10:d={duration}",
            "-filter_complex",
            (
                "[0:v]drawgrid=w=120:h=90:t=1:c=0x223044@0.5,"
                "drawtext=fontfile=/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf:"
                "text='CAM 01  %{pts\\:hms}':x=w-tw-24:y=24:fontsize=22:"
                "fontcolor=0x9fb3c8[bg];"
                f"[bg][1:v]overlay=x='{x_expr}':y={y}:enable='{enable}'"
            ),
            "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p",
            str(out),
        ],
        check=True,
    )
    return out


def main() -> int:
    env = load_env(ENV_FILE)
    base = f"http://127.0.0.1:{env['OJU_LOCAL_API_PORT']}"
    client = Client(base)

    wait_health(client)

    status, payload = client.json("GET", "/api/v1/auth/setup/status")
    expect(status == 200, f"setup/status: {status} {payload}")
    if payload.get("setup_required", True):
        status, payload = client.json(
            "POST",
            "/api/v1/auth/setup",
            {
                "token": env["OJU_SETUP_TOKEN"],
                "organization_name": env["OJU_DEMO_ORG_NAME"],
                "organization_slug": env["OJU_DEMO_ORG_SLUG"],
                "owner_email": env["OJU_DEMO_OWNER_EMAIL"],
                "owner_password": env["OJU_DEMO_OWNER_PASSWORD"],
                "owner_display_name": env["OJU_DEMO_OWNER_NAME"],
            },
        )
        expect(status == 201, f"setup: {status} {payload}")
        print("setup concluído")
    else:
        print("setup já concluído")

    status, payload = client.json(
        "POST",
        "/api/v1/auth/login",
        {
            "email": env["OJU_DEMO_OWNER_EMAIL"],
            "password": env["OJU_DEMO_OWNER_PASSWORD"],
        },
    )
    expect(status == 200, f"login: {status} {payload}")
    print("login ok")

    status, profiles = client.json("GET", "/api/v1/orgs/demo/profiles")
    expect(status == 200, f"profiles: {status} {profiles}")
    by_name = {p["name"]: p["id"] for p in profiles}
    for name, masks in PROFILES.items():
        if name in by_name:
            continue
        status, created = client.json(
            "POST",
            "/api/v1/orgs/demo/profiles",
            {"name": name, "masks": masks, "roi": None, "settings": {}},
        )
        expect(status == 201, f"profile {name}: {status} {created}")
        by_name[name] = created["id"]
    print(f"perfis: {', '.join(sorted(by_name))}")

    status, videos = client.json("GET", "/api/v1/orgs/demo/videos")
    expect(status == 200, f"videos: {status} {videos}")
    existing = {v["filename"] for v in videos}

    for name, duration, y, x_expr, enable, profile in VIDEOS:
        if name in existing:
            print(f"{name}: já existe")
            continue
        path = make_video(name, duration, y, x_expr, enable)
        status, payload = client.upload(path, by_name.get(profile))
        expect(status == 201, f"upload {name}: {status} {payload}")
        job = payload.get("job")
        if job:
            wait_job(client, job["id"])
        print(f"{name}: enviado e analisado ({payload['video']['id'][:8]})")

    status, videos = client.json("GET", "/api/v1/orgs/demo/videos")
    expect(status == 200, f"videos: {status} {videos}")
    if not videos:
        raise SystemExit("nenhum vídeo no catálogo")

    first = videos[0]
    status, events = client.json("GET", f"/api/v1/orgs/demo/videos/{first['id']}/events")
    expect(status == 200, f"events: {status} {events}")
    if events:
        status, _ = client.json(
            "PATCH",
            f"/api/v1/orgs/demo/events/{events[0]['id']}",
            {"review_status": "confirmed", "notes": "Pessoa identificada na portaria."},
        )
        expect(status == 200, f"review: {status}")
    if len(events) > 1:
        client.json(
            "PATCH",
            f"/api/v1/orgs/demo/events/{events[1]['id']}",
            {"review_status": "dismissed"},
        )
    print(f"eventos: {len(events)} (1 confirmado, 1 descartado)")

    status, keys = client.json("GET", "/api/v1/orgs/demo/api-keys")
    expect(status == 200, f"api-keys: {status} {keys}")
    if not any(k.get("name") == "ingest-portaria" for k in keys):
        status, created = client.json(
            "POST",
            "/api/v1/orgs/demo/api-keys",
            {"name": "ingest-portaria", "scopes": ["ingest:write"]},
        )
        expect(status == 201, f"api-key: {status} {created}")
    print("api key criada")

    status, groups = client.json("GET", "/api/v1/orgs/demo/groups")
    expect(status == 200, f"groups: {status} {groups}")
    group_ids = {g["name"]: g["id"] for g in groups}

    status, members = client.json("GET", "/api/v1/orgs/demo/members")
    expect(status == 200, f"members: {status} {members}")
    member_emails = {m.get("email") for m in members}
    for email, display_name, group in [
        ("ana.souza@openoju.dev", "Ana Souza", "Operator"),
        ("bruno.lima@openoju.dev", "Bruno Lima", "Viewer"),
    ]:
        if email in member_emails:
            continue
        status, invite = client.json(
            "POST",
            "/api/v1/orgs/demo/members/invite",
            {"email": email, "group_ids": [group_ids[group]]},
        )
        expect(status == 201, f"invite {email}: {status} {invite}")
        guest = Client(base)
        status, accepted = guest.json(
            "POST",
            "/api/v1/auth/invitations/accept",
            {
                "token": invite["token"],
                "password": "DemoPassw0rd!2026",
                "display_name": display_name,
            },
        )
        expect(status == 200, f"accept {email}: {status} {accepted}")
        print(f"membro criado: {display_name} ({group})")

    status, privacy = client.json(
        "PUT",
        "/api/v1/orgs/demo/privacy",
        {
            "legal_basis": "legitimate_interest",
            "retention_media_days": 30,
            "retention_event_months": 12,
            "retention_access_logs_months": 6,
            "retention_audit_months": 12,
            "dpo_name": "Ana Souza",
            "dpo_email": "dpo@openoju.dev",
            "privacy_policy_version": "2026.12",
            "privacy_policy_url": "https://openoju.dev/privacidade",
            "camera_notice_text": (
                "Este local é monitorado por câmeras para segurança patrimonial. "
                "Imagens retidas por até 30 dias. Contato do DPO: dpo@openoju.dev"
            ),
        },
    )
    expect(status == 200, f"privacy: {status} {privacy}")
    print("privacidade configurada")

    print("seed concluído")
    return 0


if __name__ == "__main__":
    sys.exit(main())
