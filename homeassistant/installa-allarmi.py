"""Installazione locale degli avvisi Wi-Fire via API Home Assistant."""

from contextlib import contextmanager
import getpass
import json
import os
from pathlib import Path
import sys
import time
from urllib.parse import urlsplit

import requests
import yaml
from websockets.sync.client import connect


ROOT = Path(__file__).resolve().parent
BASE = os.environ.get("HA_URL", "").rstrip("/")
ROUTE = "stufa-micronova"
ALARM_ID = "wi_fire_allarme_vertigo"
ENDPOINT = f"/api/config/automation/config/{ALARM_ID}"


@contextmanager
def access():
    if os.environ.get("HA_TOKEN"):
        yield os.environ["HA_TOKEN"]
        return
    print("Accesso locale a Home Assistant", BASE)
    with requests.Session() as session:
        session.trust_env = False

        def auth(path, data):
            res = session.post(BASE + path, json=data, timeout=15, allow_redirects=False)
            if res.status_code != 200:
                raise RuntimeError(f"Accesso HA: HTTP {res.status_code}")
            return res.json()

        flow = auth("/auth/login_flow", {"handler": ["homeassistant", None],
                                         "client_id": BASE + "/", "redirect_uri": BASE + "/"})
        if flow.get("step_id") != "init":
            raise RuntimeError("Usa l'editor HA per installare allarmi.yaml")
        user = input("Utente HA: ").strip()
        answer = auth("/auth/login_flow/" + flow["flow_id"], {
            "username": user, "password": getpass.getpass("Password HA (nascosta): "),
            "client_id": BASE + "/",
        })
        if answer.get("step_id") == "mfa":
            answer = auth("/auth/login_flow/" + flow["flow_id"], {
                "code": getpass.getpass("Codice MFA: "), "client_id": BASE + "/",
            })
        if answer.get("type") != "create_entry":
            raise RuntimeError("Accesso rifiutato o secondo fattore da completare")
        res = session.post(BASE + "/auth/token", data={
            "grant_type": "authorization_code", "code": answer["result"], "client_id": BASE + "/",
        }, timeout=12, allow_redirects=False)
        res.raise_for_status()
        tokens = res.json()
        try:
            yield tokens["access_token"]
        finally:
            session.post(BASE + "/auth/token", data={"action": "revoke", "token": tokens["refresh_token"]},
                         timeout=12, allow_redirects=False).raise_for_status()


def patch_dashboard(config, source):
    """Conserva tutte le personalizzazioni al di fuori della tessera allarmi."""
    def main_view(board):
        return next(v for v in board["views"] if v["path"] == "stufa")

    def alert(card):
        return card.get("entity") == "sensor.stufa_micronova_allarmi_da_stato" or (
            card.get("type") == "markdown" and "AL6" in card.get("content", "")
            and "sensor.stufa_micronova_allarme_grezzo_0x33" in card["content"]
        )

    def card_list(view):
        matches = [(s["cards"], i) for s in view["sections"]
                   for i, card in enumerate(s["cards"]) if alert(card)]
        if len(matches) != 1:
            raise ValueError("Tessera allarmi Wi-Fire assente o ambigua")
        return matches[0]

    view, new = main_view(config), main_view(source)
    cards, index = card_list(view)
    replacement, pos = card_list(new)
    cards[index] = replacement[pos]
    for badge in view.get("badges", []):
        if badge.get("entity") == "sensor.stufa_micronova_stato":
            visibility = next(b["visibility"] for b in new["badges"] if b.get("entity") == badge["entity"])
            if visibility[0] not in badge.setdefault("visibility", []):
                badge["visibility"].append(visibility[0])


def install(token):
    with requests.Session() as session, connect(
        "wss://" + urlsplit(BASE).netloc + "/api/websocket", proxy=None, open_timeout=8
    ) as sock:
        session.trust_env = False
        session.headers["Authorization"] = "Bearer " + token
        if json.loads(sock.recv(timeout=8))["type"] != "auth_required":
            raise RuntimeError("Risposta Home Assistant inattesa")
        sock.send(json.dumps({"type": "auth", "access_token": token}))
        if json.loads(sock.recv(timeout=8))["type"] != "auth_ok":
            raise RuntimeError("Accesso Home Assistant rifiutato")

        def ws(kind, **kwargs):
            sock.send(json.dumps({"type": kind, "id": next(ids), **kwargs}))
            reply = json.loads(sock.recv(timeout=15))
            if not reply.get("success"):
                raise RuntimeError(f"{kind}: {reply.get('error', {}).get('code')}")
            return reply["result"]

        ids = iter(range(1, 50))
        automation = yaml.safe_load((ROOT / "allarmi.yaml").read_text(encoding="utf-8-sig"))
        board = yaml.safe_load((ROOT / "dashboard.yaml").read_text(encoding="utf-8-sig"))
        states = {s["entity_id"]: s["state"] for s in ws("get_states")}
        for suffix in ("stato", "allarme_grezzo_0x33", "collegamento_seriale", "temperatura_fumi"):
            if "sensor.stufa_micronova_" + suffix not in states:
                raise ValueError(f"Sensore Wi-Fire mancante: {suffix}")
        mobile = sorted("notify." + x for x in ws("get_services").get("notify", {})
                        if x.startswith("mobile_app_"))
        if not mobile:
            raise ValueError("Nessuna app Companion registrata per le notifiche")
        for i, service in enumerate(mobile, 1):
            print(i, service)
        choice = int(input("Numero del tuo telefono: ")) if len(mobile) > 1 else 1
        if not 1 <= choice <= len(mobile):
            raise ValueError("Telefono non valido")
        automation["variables"]["telefono"] = mobile[choice - 1]
        old = ws("lovelace/config", url_path=ROUTE, force=True)
        new = json.loads(json.dumps(old))
        patch_dashboard(new, board)
        saved = session.get(BASE + ENDPOINT, timeout=12, allow_redirects=False)
        if saved.status_code not in (200, 404):
            raise RuntimeError(f"Lettura configurazione automazione: HTTP {saved.status_code}")
        original = saved.json() if saved.status_code == 200 else None
        if original and original.get("alias") != automation["alias"]:
            raise ValueError("ID occupato da un'altra automazione")
        location = Path(os.environ.get("LOCALAPPDATA", Path.home() / ".local" / "share")) / "Micronova" / "Installazione" / "allarmi"
        location.mkdir(exist_ok=True, parents=True)
        backup = location / f"prima-{time.time_ns()}.json"
        backup.write_text(json.dumps({"dashboard": old, "automation": original}, indent=2), encoding="utf-8")
        print("Backup locale", backup)
        if original != automation:
            result = session.post(BASE + ENDPOINT, json=automation, timeout=30, allow_redirects=False)
            if result.status_code != 200 or result.json().get("result") != "ok":
                raise RuntimeError(f"Salvataggio automazione: HTTP {result.status_code}")
        check = session.get(BASE + ENDPOINT, timeout=12, allow_redirects=False).json()
        if any(check.get(k) != v for k, v in automation.items()):
            raise RuntimeError("Verifica automazione fallita")
        if new != old:
            if old != ws("lovelace/config", url_path=ROUTE, force=True):
                raise RuntimeError("Dashboard cambiata durante l'installazione")
            ws("lovelace/config/save", url_path=ROUTE, config=new)
        if new != ws("lovelace/config", url_path=ROUTE, force=True):
            raise RuntimeError("Verifica dashboard fallita")
        entities = [e for e in ws("config/entity_registry/list")
                    if e["entity_id"].startswith("automation.") and e["unique_id"] == ALARM_ID]
        if len(entities) != 1:
            raise RuntimeError("Controllare l'abilitazione dell'automazione in HA")
        entity_id = entities[0]["entity_id"]
        if session.get(BASE + "/api/states/" + entity_id, timeout=8, allow_redirects=False).json()["state"] != "on":
            raise RuntimeError("Automazione disabilitata in HA")
        print("Dashboard e automazione verificate.", entity_id, mobile[choice - 1])


if __name__ == "__main__":
    try:
        url = urlsplit(BASE)
        if url.scheme != "https" or not url.hostname or url.username or url.password or url.path or url.query or url.fragment:
            raise ValueError("Imposta HA_URL con la sola origine HTTPS del server Home Assistant")
        with access() as token:
            install(token)
    except Exception as exc:
        print("Verifica installazione:", str(exc) if isinstance(exc, (ValueError, RuntimeError)) else type(exc).__name__)
        sys.exit(1)
