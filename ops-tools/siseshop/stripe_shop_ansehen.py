#!/usr/bin/env python3
"""
Stripe-Shop (Svelte/Strapi auf node1) lokal im Browser ansehen – nur lesen, nichts auf node1 ändern (08.12.2026).

node1 ist von außen gesperrt; Traefik auf node1 liefert den Shop nur für den Host „sicherheit.meesenburg.com“ aus.
Das Skript baut einen SSH-Tunnel (nur Portweiterleitung, -N) von localhost:8443 zu 127.0.0.1:443 auf node1 und öffnet ein
eigenes Chrome-Fenster (eigenes Profil), das sicherheit.meesenburg.com auf den Tunnel umleitet. Das normale Chrome bleibt unberührt.

    python3 stripe_shop_ansehen.py          # Ende mit Strg+C (schließt den Tunnel)

Hinweis: Das Zertifikat auf node1 ist abgelaufen (Domain zeigt seit der Rückkehr zum JTL-Shop nicht mehr auf node1) –
Chrome warnt; „Erweitert → Weiter zu …“ entscheidet der Nutzer selbst.
Achtung: Bestellungen/Anmeldungen dort laufen gegen das echte Stripe-Shop-Backend – nur ansehen.
"""
import os, subprocess, sys, tempfile, time

HOST, TUNNEL = "sicherheit.meesenburg.com", 8443


def main():
    tunnel = subprocess.Popen(["ssh", "-N", "-o", "ExitOnForwardFailure=yes", "-o", "ServerAliveInterval=30",
                               "-L", f"127.0.0.1:{TUNNEL}:127.0.0.1:443", "node1"])
    time.sleep(3)
    if tunnel.poll() is not None:
        sys.exit("SSH-Tunnel zu node1 ließ sich nicht aufbauen")
    profile = os.path.join(tempfile.gettempdir(), "stripe-shop-chrome")
    subprocess.run(["open", "-na", "Google Chrome", "--args", f"--user-data-dir={profile}",
                    f"--host-resolver-rules=MAP {HOST}:443 127.0.0.1:{TUNNEL}", f"https://{HOST}/"], check=False)
    print(f"Tunnel offen: https://{HOST}/ im eigenen Chrome-Fenster (Ende mit Strg+C)", flush=True)
    try:
        tunnel.wait()
    except KeyboardInterrupt:
        tunnel.terminate()


if __name__ == "__main__":
    main()
