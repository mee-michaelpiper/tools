#!/usr/bin/env bash
# 09.12.2026 – Prod-ES-Worker/InvoiceDispatch: Portal-Eintrag „Nach Korrektur durch com4vision erneut zur Prüfung“ für
# 900011211, 900011237, 900011238 nachtragen. Die Dateien wurden um 11:21 UTC korrekt in die Validierung gelegt (Log es-apiservice),
# der Eintrag ging aber verloren: Der Worker-Lauf 11:19–11:21:38 hat den vorher gelesenen Stand zurückgeschrieben (behoben in Worker
# nach Web 1.7.4). Zeitpunkte = Zeitstempel der Log-Zeile „… erneut in Validierung\ZugFerd gelegt“.
# Erst direkt NACH einem Worker-Lauf ausführen (Log „Rechnungsversand: … ausgewertet“), sonst überschreibt der alte Worker es wieder.
# Nur den Verlauf ergänzen, Status NICHT setzen – den bildet der Worker aus dem Verlauf (09.12.2026: die Rechnungen waren beim
# Nachtrag schon versendet, ein gesetzter Status „in Arbeit“ stand bis zum nächsten Lauf falsch da).
# Mehrfaches Ausführen ändert nichts (Filter: Eintrag noch nicht vorhanden). Nur mit ausdrücklicher Freigabe (erteilt 09.12.2026).
set -euo pipefail
export MONGO_CS="$(az keyvault secret show --vault-name kv-meesenburg-prod -n MongoDBConnectionString --query value -o tsv)"
cd "$(dirname "$0")/../tools/mongowrite"
FOLDER="Nach Korrektur durch com4vision erneut zur Prüfung (Portal, M.Piper@meesenburg.de)"
add() { # $1 Id, $2 Datei, $3 Zeitpunkt UTC
  dotnet run --no-build -- update Prod-ES-Worker InvoiceDispatch \
    "{\"_id\":\"$1\",\"Events.Folder\":{\"\$ne\":\"$FOLDER\"}}" \
    "{\"\$push\":{\"Events\":{\"AtUtc\":{\"\$date\":\"$3\"},\"Folder\":\"$FOLDER\",\"File\":\"$2\",\"Status\":1}}}"
}
add "ZUGFeRD:900011211" "Rechnung 900011211.pdf" "2026-12-09T11:21:32.911Z"
add "ZUGFeRD:900011237" "Rechnung 900011237.pdf" "2026-12-09T11:21:35.435Z"
add "ZUGFeRD:900011238" "Stornierung 900011238.pdf" "2026-12-09T11:21:38.050Z"
