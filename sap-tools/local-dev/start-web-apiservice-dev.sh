#!/bin/zsh
# Lokales Portal (https://localhost:7009) mit lokalem ApiService (start-apiservice-dev.sh, Port 7523) – z. B. für den Rechnungsversand.
cd /Users/piper/repos/Meesenburg.ES
export Logging__Mongo__Enabled=false ConnectionStrings__keyVault=https://kv-meesenburg-prod.vault.azure.net/ News__MailEnabled=false Cache__Provider=Mongo
exec env services__apiservice__https__0=https://localhost:7523 services__meesenburg-es-api-sapdata__http__0=http://localhost:5241 \
  services__meesenburg-es-dataworker__http__0=http://localhost:5471 \
  dotnet run --no-build --launch-profile https --project src/Meesenburg.ES.Web/Meesenburg.ES.Web.csproj
