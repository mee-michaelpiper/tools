#!/usr/bin/env python3
"""
Alle Einträge der Liste „Problemverfolgung“ (Teams eCommers SiSe → Shopentwicklung) nur LESEN und lokal ablegen (30.11.2026).
Zugang wie feedback_liste.py: App „SiSe-Shop (Test)“, Sites.Selected auf der Kanal-Website, Geheimnis aus dem Key Vault.

    SECRET=$(az keyvault secret show --vault-name kv-meesenburg-prod --name SiseShop-Feedback-Graph-Secret --query value -o tsv) \\
        python3 problemverfolgung_lesen.py <ausgabeordner>

Schreibt <ausgabeordner>/eintraege.json (alle Felder) und lädt verlinkte Screenshots der Kanal-Website nach <ausgabeordner>/bilder/.
Enthält Namen der Melder → Ausgabe nur lokal, nie ins Git. Gibt weder Geheimnis noch Token aus.
"""
import html, json, os, re, sys, urllib.error, urllib.parse, urllib.request

TENANT = "a7473855-450e-4993-befa-62446ec6444b"
CLIENT = "5778bd95-d2c5-4126-a1f8-b018a799b84f"
SITE = os.environ.get("SITE", "meesenburggroup.sharepoint.com,db2b789b-73ea-42db-b6d1-218d01b9241f,c85b925a-d554-40f4-be54-e412f3826a16")
LIST = os.environ.get("LIST", "f35598fb-8c5f-4339-8dee-212b144e140a")   # Id der Liste „Problemverfolgung“ (Name liefert bei /items 404)


def token():
    data = urllib.parse.urlencode({"client_id": CLIENT, "client_secret": os.environ["SECRET"],
                                   "scope": "https://graph.microsoft.com/.default", "grant_type": "client_credentials"}).encode()
    return json.load(urllib.request.urlopen(f"https://login.microsoftonline.com/{TENANT}/oauth2/v2.0/token", data))["access_token"]


TOKEN = token()


def get(url, raw=False):
    if not url.startswith("https://"): url = "https://graph.microsoft.com/v1.0/" + url
    req = urllib.request.Request(url, headers={"Authorization": "Bearer " + TOKEN})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read() if raw else json.load(r)


def text(value):
    """Rich-Text der Problembeschreibung lesbar machen"""
    if not isinstance(value, str): return value
    t = re.sub(r"<br\s*/?>|</p>|</div>|</li>", "\n", value, flags=re.I)
    return html.unescape(re.sub(r"<[^>]+>", "", t)).strip()


def main(out):
    os.makedirs(os.path.join(out, "bilder"), exist_ok=True)
    items, url = [], f"sites/{SITE}/lists/{LIST}/items?$expand=fields&$top=200"
    while url:
        page = get(url)
        items += page["value"]
        url = page.get("@odata.nextLink")
    result = []
    for it in items:
        f = it["fields"]
        desc_html = f.get("Description") or ""
        entry = {k: v for k, v in f.items() if not k.startswith(("@", "_")) and k not in ("ContentType", "Edit", "LinkTitle", "LinkTitleNoMenu", "ItemChildCount", "FolderChildCount", "AppAuthorLookupId", "AppEditorLookupId")}
        entry["Description"] = text(desc_html)
        entry["Id"] = it["id"]; entry["Created"] = it.get("createdDateTime"); entry["Modified"] = it.get("lastModifiedDateTime")
        entry["CreatedBy"] = (it.get("createdBy", {}).get("user") or it.get("createdBy", {}).get("application") or {}).get("displayName")
        # Screenshots aus der Dokumentbibliothek der Kanal-Website (Links in der Beschreibung oder Spalte Screenshot)
        links = set(re.findall(r'https://[^"\s<>]+\.(?:png|jpe?g|webp)', desc_html + json.dumps(f.get("Screenshot") or "")))
        entry["Bilder"] = []
        for link in sorted(links):
            try:
                share = "u!" + __import__("base64").urlsafe_b64encode(link.encode()).decode().rstrip("=")
                content = get(f"shares/{share}/driveItem/content", raw=True)
                name = f"{it['id']}_{os.path.basename(urllib.parse.unquote(link.split('?')[0]))}"
                open(os.path.join(out, "bilder", name), "wb").write(content)
                entry["Bilder"].append(name)
            except urllib.error.HTTPError as e:
                entry["Bilder"].append(f"nicht ladbar ({e.code}): {link}")
        result.append(entry)
    json.dump(result, open(os.path.join(out, "eintraege.json"), "w"), ensure_ascii=False, indent=1, default=str)
    print(f"{len(result)} Einträge → {out}/eintraege.json, Bilder: {sum(len([b for b in e['Bilder'] if not b.startswith('nicht')]) for e in result)}")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "exports/problemverfolgung")
