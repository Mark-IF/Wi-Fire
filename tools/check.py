"""Verifica locale senza rete domestica, credenziali reali o dispositivo."""
import ast
import base64
from pathlib import Path
import re
import secrets
import shutil
import subprocess
import sys
import tempfile
from urllib.parse import unquote
from xml.etree import ElementTree

import yaml


ROOT = Path(__file__).resolve().parents[1]


def check_documents():
    links = 0
    for page in ROOT.rglob("*.md"):
        if any(part.startswith(".") for part in page.relative_to(ROOT).parts):
            continue
        data = page.read_text(encoding="utf-8-sig")
        refs = re.findall(r"\]\((<[^>]+>|[^)]+)\)", data)
        refs += re.findall(r'(?:src|href)="([^"]+)"', data)
        for ref in refs:
            path = unquote(ref.strip("<>").split("#")[0])
            if not path or "://" in path or path.startswith("mailto:"):
                continue
            target = (page.parent / path).resolve()
            if not target.is_relative_to(ROOT) or not target.exists():
                raise ValueError(f"{page.name}: percorso errato {path}")
            links += 1
    print(f"Collegamenti locali verificati: {links}")


def check_home_assistant():
    folder = ROOT / "homeassistant"
    board = yaml.safe_load((folder / "dashboard.yaml").read_text(encoding="utf-8-sig"))
    alarm = yaml.safe_load((folder / "allarmi.yaml").read_text(encoding="utf-8-sig"))
    assert len(board["views"]) == 4
    assert alarm["variables"]["telefono"] == ""
    calls = re.findall(r"^\s*-\s*action:\s*(.+)$", (folder / "allarmi.yaml").read_text(encoding="utf8"), re.M)
    assert calls and all("persistent_notification." in c or "{{ telefono }}" in c or "{{ lettura }}" in c for c in calls)
    confirmations = 0
    for section in board["views"][0]["sections"]:
        for item in section.get("cards", []):
            action = item.get("tap_action", {})
            if action.get("perform_action") == "button.press":
                confirmations += 1
                assert action.get("confirmation", {}).get("text")
    assert confirmations == 2
    print("Home Assistant: quattro viste, conferme e azioni degli avvisi")


def check_profiles(compile_firmware):
    with tempfile.TemporaryDirectory(prefix="wi-fire-") as directory:
        work = Path(directory)
        source = ROOT / "firmware"
        for pattern in ("*.yaml", "*.h"):
            for path in source.glob(pattern):
                if path.name not in {"secrets.yaml", "secrets.example.yaml"}:
                    shutil.copyfile(path, work / path.name)
        dummy = yaml.safe_load((source / "secrets.example.yaml").read_text(encoding="utf-8"))
        dummy["micronova_api_key"] = base64.b64encode(secrets.token_bytes(32)).decode()
        (work / "secrets.yaml").write_text(yaml.safe_dump(dummy), encoding="utf-8")
        cli = [sys.executable, "-m", "esphome"]
        for profile in ("banco-rx-tre-fili.yaml", "stufa-micronova-tre-fili.yaml", "wi-fire.yaml"):
            subprocess.run(cli + ["config", profile], cwd=work, stdout=subprocess.DEVNULL, check=True)
        if compile_firmware:
            subprocess.run(cli + ["compile", "wi-fire.yaml"], cwd=work, check=True)


if __name__ == "__main__":
    check_documents()
    for folder in ("hardware", "homeassistant", "firmware", "tools"):
        for path in (ROOT / folder).rglob("*.py"):
            if ".esphome" not in path.parts:
                ast.parse(path.read_text(encoding="utf-8-sig"), filename=str(path))
    for path in (ROOT / "hardware").rglob("*.svg"):
        ElementTree.parse(path)
    check_home_assistant()
    check_profiles("--compile" in sys.argv)
