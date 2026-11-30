#!/usr/bin/env python3
"""
Neue Shop-Version im Teams-Kanal „Shopentwicklung“ (Team eCommers SiSe) melden (30.11.2026).
Inhalt aus den Änderungshinweisen des Shops: src/Meesenburg.SiseShop.Web/ReleaseNotes/<version>.json (Bereich, Art, Text, Nr. aus der Problemverfolgung).

Weg: Teams-„Workflows“-Webhook des Kanals (Vorlage „Bei Empfang einer Webhookanforderung in einem Kanal posten“). Die Webhook-Adresse ist ein
Geheimnis (wer sie kennt, kann in den Kanal posten) → Key Vault „SiseShop-Teams-Release-Webhook“, nie ins Git.

    python3 teams_release_post.py 0.2.1 --env test --dry-run         # zeigt nur die Karte
    WEBHOOK=$(az keyvault secret show --vault-name kv-meesenburg-prod --name SiseShop-Teams-Release-Webhook --query value -o tsv) \\
        python3 teams_release_post.py 0.2.1 --env test                # postet

Optionen: --repo <Pfad zum Shop-Repo> (Standard ~/repos/Meesenburg.SiseShop.POC), --url <Shop-Adresse der Umgebung>.
"""
import argparse, json, os, sys, urllib.request

ENVS = {"test": ("Testbetrieb", "https://shop-test.meesenburg-service.de"), "prod": ("Livebetrieb", "https://sicherheit.meesenburg.com")}
KINDS = {"new": "Neu", "improved": "Verbessert", "fixed": "Behoben"}


def card(note, env_name, url):
    v = note["version"]
    body = [
        {"type": "TextBlock", "size": "Large", "weight": "Bolder", "text": f"Shop {v} im {env_name}", "wrap": True},
        {"type": "TextBlock", "spacing": "None", "isSubtle": True, "text": f"{note.get('title', '')} · {'.'.join(reversed(note.get('date', '').split('-')))}", "wrap": True},
    ]
    if note.get("summary"):
        body.append({"type": "TextBlock", "text": note["summary"], "wrap": True})
    for kind in ("fixed", "improved", "new"):
        items = [i for i in note.get("items", []) if i.get("kind", "new") == kind]
        if not items: continue
        body.append({"type": "TextBlock", "weight": "Bolder", "spacing": "Medium", "text": KINDS[kind]})
        lines = []
        for i in items:
            nr = f" (Nr. {', '.join(str(t) for t in i['tickets'])})" if i.get("tickets") else ""
            lines.append(f"- **{i.get('topic', 'Allgemein')}:** {i['text']}{nr}")
        body.append({"type": "TextBlock", "spacing": "Small", "wrap": True, "text": "\n".join(lines)})
    tickets = sorted({t for i in note.get("items", []) for t in i.get("tickets", [])})
    if tickets:
        body.append({"type": "TextBlock", "isSubtle": True, "wrap": True, "spacing": "Medium",
                     "text": f"In der Liste „Problemverfolgung“ bei Nr. {', '.join(map(str, tickets))} bitte „Behoben in Version“ = {v} eintragen und nach dem Test auf „Erledigt“ setzen."})
    return {
        "type": "message",
        "attachments": [{"contentType": "application/vnd.microsoft.card.adaptive", "content": {
            "$schema": "http://adaptivecards.io/schemas/adaptive-card.json", "type": "AdaptiveCard", "version": "1.4", "body": body,
            "actions": [{"type": "Action.OpenUrl", "title": "Shop öffnen", "url": url},
                        {"type": "Action.OpenUrl", "title": "Alle Änderungen", "url": url.rstrip("/") + "/intern/aenderungen"}]}}],
    }


def main():
    p = argparse.ArgumentParser()
    p.add_argument("version"); p.add_argument("--env", default="test", choices=ENVS)
    p.add_argument("--repo", default=os.path.expanduser("~/repos/Meesenburg.SiseShop.POC")); p.add_argument("--url")
    p.add_argument("--dry-run", action="store_true")
    a = p.parse_args()
    version = a.version.lstrip("v")
    path = os.path.join(a.repo, "src/Meesenburg.SiseShop.Web/ReleaseNotes", f"{version}.json")
    if not os.path.exists(path): sys.exit(f"Keine Änderungshinweise für {version}: {path}")
    env_name, url = ENVS[a.env]
    msg = card(json.load(open(path, encoding="utf-8")), env_name, a.url or url)
    if a.dry_run:
        print(json.dumps(msg, ensure_ascii=False, indent=1)); return
    hook = os.environ.get("WEBHOOK") or sys.exit("WEBHOOK fehlt (Key Vault SiseShop-Teams-Release-Webhook)")
    req = urllib.request.Request(hook, data=json.dumps(msg).encode(), headers={"Content-Type": "application/json"}, method="POST")
    with urllib.request.urlopen(req, timeout=30) as r:
        print(f"Gepostet: Shop {version} ({env_name}) – HTTP {r.status}")


if __name__ == "__main__":
    main()
