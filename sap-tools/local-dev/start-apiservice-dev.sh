#!/bin/zsh
# Lokaler ApiService (https://localhost:7523) – liest die Prod-Daten (z. B. Rechnungsversand Prod-ES-Worker) wie die AKS-Replikate.
# Achtung: Schreibende Knöpfe (z. B. Rechnungsversand „Erneut versuchen“) wirken auf die echte Datendrehscheibe. Nur kurz laufen lassen
# (JobWatchdogService gleicht wie ein drittes Replikat ab). Jobs nur über Mongo, kein Service Bus.
cd /Users/piper/repos/Meesenburg.ES
export Logging__Mongo__Enabled=false ConnectionStrings__keyVault=https://kv-meesenburg-prod.vault.azure.net/ Jobs__Transport=Mongo
exec dotnet run --no-build --launch-profile https --project src/Meesenburg.ES.ApiService/Meesenburg.ES.ApiService.csproj
