"""Configura Syncthing de esta PC: solo red local, sin nube, sin intermediarios.
Uso: python syncthing_config.py [--red]   (--red: acepta conexiones de la red de casa)
Sin --red solo escucha en esta PC. Lee la clave de la API del config.xml local, no la muestra."""
import json, sys, urllib.request, xml.etree.ElementTree as ET
from pathlib import Path
RAIZ = Path(__file__).resolve().parent.parent
HOME = RAIZ / "herramientas" / "syncthing-datos"
gui = ET.parse(HOME / "config.xml").getroot().find("gui")
URL, CLAVE = "http://" + gui.findtext("address"), gui.findtext("apikey")

def api(metodo, ruta, cuerpo=None):
    r = urllib.request.Request(URL + ruta, method=metodo, headers={"X-API-Key": CLAVE},
                               data=None if cuerpo is None else json.dumps(cuerpo).encode())
    with urllib.request.urlopen(r, timeout=10) as x:
        t = x.read()
    return json.loads(t) if t.strip() else None

if __name__ == "__main__":
    red = "--red" in sys.argv
    api("PATCH", "/rest/config/options", {
        "listenAddresses": ["tcp://0.0.0.0:22000"] if red else ["tcp://127.0.0.1:22000"],
        "globalAnnounceEnabled": False, "relaysEnabled": False, "natEnabled": False,
        "localAnnounceEnabled": red, "urAccepted": -1, "crashReportingEnabled": False,
        "autoUpgradeIntervalH": 0, "startBrowser": False})
    yo = api("GET", "/rest/system/status")["myID"]
    previa = {f["id"]: f for f in api("GET", "/rest/config/folders")}.get("canal", {})
    api("PUT", "/rest/config/folders/canal", {
        "id": "canal", "label": "canal", "path": str(RAIZ / "guiones"), "type": "sendreceive",
        "devices": previa.get("devices") or [{"deviceID": yo}],
        # copia de lo que se borre o cambie desde otro equipo, 90 dias
        "versioning": {"type": "staggered", "params": {"maxAge": "7776000"},
                       "fsPath": str(HOME / "versiones"), "fsType": "basic", "cleanupIntervalS": 3600}})
    o = api("GET", "/rest/config/options")
    print({k: o[k] for k in ("listenAddresses", "globalAnnounceEnabled", "relaysEnabled", "natEnabled", "localAnnounceEnabled", "urAccepted")})
    print("carpetas:", [(f["id"], f["path"]) for f in api("GET", "/rest/config/folders")])
