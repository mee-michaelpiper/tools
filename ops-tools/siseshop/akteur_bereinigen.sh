#!/bin/bash
# KI-Hinweise aus Akteur-Feldern der Shop-Datenbank entfernen (01.12.2026).
# Hintergrund: Die Inhalts-Überarbeitung vom 04.11.2026 lief mit dem Akteur „Überarbeitung (Claude, Prüfung offen)“; ein Preis-Sync
# vom 27.10.2026 mit „Portal (Claude (Preise wiederherstellen))“. Regel: keine Hinweise auf KI in Datenbankeinträgen.
# Geändert werden nur Felder, deren Name auf „By“ endet (CreatedBy, UpdatedBy, PublishedBy, Versions[].PublishedBy, UploadedBy …)
# oder „Trigger“ heißt – Inhaltstexte bleiben unberührt. Gibt keine Zugangsdaten aus.
#
#   ./akteur_bereinigen.sh local            # zeigt nur, was geändert würde (lokale Aspire-Mongo, DB siseshop)
#   ./akteur_bereinigen.sh local --apply    # ändert
#   ./akteur_bereinigen.sh test  [--apply]  # Testbetrieb (Dev-Sise-Shop im Mongo-Cluster, Verbindung aus dem Key Vault; az-Anmeldung nötig)
set -euo pipefail
target="${1:-}"; apply="${2:-}"
[[ "$target" == local || "$target" == test ]] || { echo "Aufruf: $0 local|test [--apply]"; exit 1; }
[[ -z "$apply" || "$apply" == --apply ]] || { echo "Unbekannte Option: $apply"; exit 1; }

local=$(podman ps --format '{{.Names}}' | grep -m1 -i mongo) || { echo "Lokale Mongo läuft nicht (Aspire starten) – sie wird auch für den Test als mongosh-Werkzeug gebraucht."; exit 1; }

read -r -d '' JS <<'EOF' || true
const APPLY = process.env.APPLY === '1';
db = db.getSiblingDB(process.env.DB);
// „Überarbeitung (Claude, Prüfung offen)“ → „Überarbeitung (Prüfung offen)“, „Portal (Claude (Preise …))“ → „Portal (Preise …)“
const clean = s => s.replace(/Claude,\s*/g, '').replace(/Claude \((.*)\)/g, '$1').replace(/\s*\bClaude\b\s*/g, ' ').trim();
const isActor = k => /By$/.test(k) || k === 'Trigger';
// Pfade sammeln und nur diese Felder per $set ändern – der Rest des Dokuments (Zahlentypen usw.) bleibt unangetastet
function scan(v, key, path, out) {
  if (typeof v === 'string') { if (isActor(key) && /Claude/i.test(v)) out.push([path, v, clean(v)]); return; }
  if (Array.isArray(v)) { v.forEach((x, i) => scan(x, key, `${path}.${i}`, out)); return; }
  if (v && typeof v === 'object' && !(v instanceof Date) && v._bsontype === undefined)
    for (const k of Object.keys(v)) scan(v[k], k, path ? `${path}.${k}` : k, out);
}
let total = 0;
db.getCollectionNames().filter(c => !c.endsWith('.chunks')).sort().forEach(c => {
  const seen = {}; let docs = 0;
  db[c].find().forEach(d => {
    const out = []; scan(d, '', '', out);
    if (!out.length) return;
    docs++; out.forEach(([, a, b]) => { const k = `${a} → ${b}`; seen[k] = (seen[k] || 0) + 1; });
    if (APPLY) db[c].updateOne({ _id: d._id }, { $set: Object.fromEntries(out.map(([p, , b]) => [p, b])) });
  });
  if (docs) { total += docs; print(`${c}: ${docs} Dokumente`); Object.entries(seen).forEach(([k, n]) => print(`  ${n}× ${k}`)); }
});
print(total ? (APPLY ? `Geändert: ${total} Dokumente.` : `Nur Anzeige – mit --apply ändern (${total} Dokumente).`) : 'Nichts gefunden.');
EOF

APPLY=$([[ "$apply" == --apply ]] && echo 1 || echo 0)
if [[ "$target" == local ]]; then
  podman exec -e APPLY="$APPLY" -e DB=siseshop -e JS="$JS" "$local" sh -c 'T=""; [ -f /usr/lib/ssl/aspire/cert.pem ] && T="--tls --tlsCAFile /usr/lib/ssl/aspire/cert.pem"
    mongosh $T -u "$MONGO_INITDB_ROOT_USERNAME" -p "$MONGO_INITDB_ROOT_PASSWORD" --authenticationDatabase admin --quiet --eval "$JS"'
else
  uri=$(az keyvault secret show --vault-name kv-meesenburg-prod --name MongoDBConnectionString --query value -o tsv)
  podman cp "$HOME/repos/Meesenburg.SiseShop.POC/src/certs/meesenburg-VMCA001-CA.crt" "$local:/tmp/meesenburg-ca.crt"
  podman exec -e APPLY="$APPLY" -e DB=Dev-Sise-Shop -e JS="$JS" -e TARGET="$uri" "$local" sh -c 'mongosh "$TARGET" --tlsCAFile /tmp/meesenburg-ca.crt --quiet --eval "$JS"'
fi
