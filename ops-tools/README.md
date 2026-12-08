# ops-tools

| Ordner/Datei | Zweck |
|---|---|
| `rider/es-run-configs-auf-src.sh` | Rider-Run-/Debug-Konfigurationen von Meesenburg.ES auf `src/` umstellen (18.11.2026). Nur bei geschlossenem Rider, legt eine Sicherung von `workspace.xml` an |
| `mailbox/postfach_suchen.py` | Nur lesen: Postfach (z. B. eserp_mail@) per Graph durchsuchen – Volltext über alle Ordner inkl. Anhangnamen, optional alle Mails eines Zeitraums gefiltert nach Empfänger. App der ES-Graph-API, Secret `GraphApp-ClientSecret` aus dem Key Vault (07.12.2026, F-7) |
| `windows-ssh-deploy/README.md` | Anleitung: .NET-Dienste vom Mac per SSH (OpenSSH-MSI, `scp -O`) auf Windows-Server deployen, mit Stolpersteinen (18.11.2026) |
| `siseshop/seo_html_check.py` | Was ein Crawler ohne JavaScript sieht (Title, Canonical, Robots, H1, JSON-LD, Bilder, Links), Stichprobe der Sitemap auf Status/Canonical/noindex. Nur lesend, Standardbibliothek (18.11.2026, Prüfliste C. Feller) |
| `siseshop/feedback_liste.py` | Liste „Problemverfolgung“ im Teams-Kanal (Feedback-Knopf) per App-Zugang prüfen: Spalten und interne Namen; Geheimnis aus dem Key Vault (19.11.2026) |
| `siseshop/problemverfolgung_lesen.py` | Alle Einträge der Liste „Problemverfolgung“ nur lesen → `eintraege.json` (lokal, enthält Melder). Anhänge der Listeneinträge gehen per App nicht (Graph kennt sie nicht, SharePoint-REST lehnt Geheimnis ab) → im angemeldeten Browser über `_api/…/items?$expand=AttachmentFiles` (30.11.2026) |
| `siseshop/teams_release_post.py` | Neue Shop-Version als Karte im Teams-Kanal Shopentwicklung melden (Inhalt aus `ReleaseNotes/<version>.json`, Nr. der Problemverfolgung). Webhook-Adresse aus dem Key Vault `SiseShop-Teams-Release-Webhook`, `--dry-run` zeigt nur die Karte (30.11.2026) |
| `siseshop/akteur_bereinigen.sh` | KI-Hinweise aus Akteur-Feldern der Shop-Mongo entfernen (`…By`, `Trigger`), z. B. „Überarbeitung (Claude, Prüfung offen)“ → „Überarbeitung (Prüfung offen)“. `local`/`test`, ohne `--apply` nur Anzeige; nur betroffene Felder per `$set` (01.12.2026) |
| `siseshop/strapi_inhalte.py` | Ratgeber-/Infoseiten und FAQ aus dem Strapi des Stripe-Shops als Entwürfe in den .NET-Shop (Bilder in die Medienbibliothek, vorhandene Seiten nie überschreiben → Vergleichsentwurf `…-strapi`). Probelauf ohne `--apply` (19.11.2026) |
| `siseshop/` | Skripte aus dem SiSe-Shop-Projekt: Windows-Server (Sichtung, Passwort-Rotation, Firewall, RDP), Sicherung node2/node3, `md2pdf.py` (Berichte → PDF), Workshop-/Inhaltsskripte |
| `siseshop/lokal-admin-recht.sh` | Lokale Shop-Entwicklung: gibt dem per `az login` angemeldeten Konto die Rolle „Shop-Administration“ in der lokalen Aspire-Mongo (`siseshop`). Nötig, seit der Admin auch lokal nur per Entra anmeldet (19.11.2026). |
| `github-actions-oidc.sh` | GitHub Actions → Azure per OIDC (ohne Secrets): App-Registrierungen `github-actions-build` (AcrPush, Repos es-integration/sise-shop, Umgebung `build`) und `github-actions-deploy` (AKS nur Namespaces mee-eserp/mee-siseshop*, Repo infra, Umgebungen `test`/`prod`). Idempotent, mit Admin-Profil ausführen (19.11.2026). |
