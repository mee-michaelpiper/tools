#!/usr/bin/env python3
"""Nur lesen: Mails eines Postfachs per Graph (App-Anmeldung der ES-Graph-API) durchsuchen.

Aufruf (Secret aus dem Key Vault, wird nicht ausgegeben):
    SECRET=$(az keyvault secret show --vault-name kv-meesenburg-prod --name GraphApp-ClientSecret --query value -o tsv) \\
    python3 postfach_suchen.py eserp_mail@meesenburg.de 900011140 [--von 2026-12-01 --bis 2026-12-03] [--an fischer]

- Suchbegriff: Volltextsuche ($search) über Betreff, Text und Anhangnamen, alle Ordner (Gesendete, Posteingang/Bcc-Kopien …)
- --von/--bis: zusätzlich alle Mails im Zeitraum (gesendete und Posteingang) auflisten, optional gefiltert auf Empfänger (--an)
Anlass: Fehlermeldung F-7 (07.12.2026), Rechnung 900011140 fehlte im Rechnungsversand.
"""
import json, os, sys, urllib.parse, urllib.request

TENANT = "a7473855-450e-4993-befa-62446ec6444b"
CLIENT = "8a27b169-806f-4baf-a8a2-ab8415b611d0"  # AzureAd:ClientId in Meesenburg.ES.API.Graph
SELECT = "subject,sentDateTime,receivedDateTime,from,toRecipients,ccRecipients,bccRecipients,hasAttachments,parentFolderId"


def token():
    data = urllib.parse.urlencode({"client_id": CLIENT, "client_secret": os.environ["SECRET"],
                                   "scope": "https://graph.microsoft.com/.default", "grant_type": "client_credentials"}).encode()
    return json.load(urllib.request.urlopen(f"https://login.microsoftonline.com/{TENANT}/oauth2/v2.0/token", data))["access_token"]


def get(url, tok, search=False):
    req = urllib.request.Request(url, headers={"Authorization": f"Bearer {tok}", **({"ConsistencyLevel": "eventual"} if search else {})})
    return json.load(urllib.request.urlopen(req))


def pages(url, tok, search=False, limit=2000):
    n = 0
    while url and n < limit:
        d = get(url, tok, search)
        for m in d.get("value", []):
            n += 1
            yield m
        url = d.get("@odata.nextLink")


def addrs(m, key):
    return ", ".join(r["emailAddress"]["address"] for r in m.get(key) or [])


def show(m, tok, mailbox, folders):
    att = ""
    if m.get("hasAttachments"):
        a = get(f"https://graph.microsoft.com/v1.0/users/{mailbox}/messages/{m['id']}/attachments?$select=name", tok)
        att = " | Anhang: " + ", ".join(x["name"] for x in a.get("value", []))
    when = m.get("sentDateTime") or m.get("receivedDateTime")
    print(f"{when} [{folders.get(m.get('parentFolderId'), '?')}] von {(m.get('from') or {}).get('emailAddress', {}).get('address')} "
          f"an {addrs(m, 'toRecipients')}{' cc ' + addrs(m, 'ccRecipients') if m.get('ccRecipients') else ''} | {m.get('subject')}{att}")


def main():
    args = sys.argv[1:]
    mailbox, term = args[0], args[1]
    opt = {args[i]: args[i + 1] for i in range(2, len(args) - 1, 2)}
    tok = token()
    base = f"https://graph.microsoft.com/v1.0/users/{mailbox}"
    folders = {f["id"]: f["displayName"] for f in pages(f"{base}/mailFolders?$top=100", tok)}

    print(f"== Suche „{term}“ in allen Ordnern von {mailbox}")
    hits = list(pages(f"{base}/messages?$search=%22{urllib.parse.quote(term)}%22&$select={SELECT}&$top=50", tok, search=True))
    for m in hits:
        show(m, tok, mailbox, folders)
    print(f"({len(hits)} Treffer)")

    if "--von" in opt:
        von, bis = opt["--von"], opt.get("--bis", opt["--von"])
        flt = opt.get("--an", "").lower()
        for folder, field in (("sentitems", "sentDateTime"), ("inbox", "receivedDateTime")):
            print(f"== {folder} {von} bis {bis}" + (f", Empfänger enthält „{flt}“" if flt else ""))
            q = urllib.parse.quote(f"{field} ge {von}T00:00:00Z and {field} le {bis}T23:59:59Z")
            n = 0
            for m in pages(f"{base}/mailFolders/{folder}/messages?$filter={q}&$orderby={field}&$select={SELECT}&$top=100", tok):
                if flt and flt not in (addrs(m, "toRecipients") + addrs(m, "ccRecipients")).lower():
                    continue
                n += 1
                show(m, tok, mailbox, folders)
            print(f"({n} Mails)")


if __name__ == "__main__":
    main()
