# -*- coding: utf-8 -*-
"""Vigilant dels serveis de mapes de l'app Territori.

Demana a cada font un tros de mapa conegut (vegeu sondes.json) i comprova que
torna una imatge de veres. Les fonts que fallen es tornen a provar al cap
d'una estona; si continuen fallant, el programa acaba amb error.

Us:  python sonda.py [--espera SEGONS] [--informe FITXER]
Nomes llig dades publiques i nomes usa la biblioteca estandard de Python, de
manera que es pot executar igual a GitHub i en un ordinador.
"""
import argparse
import json
import math
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

# Nom amb que el vigilant es presenta als servidors (el mateix de l'app).
AGENT = "com.panograma.territori (vigilant)"
TEMPS_MAXIM = 30  # segons d'espera per resposta
R = 6378137.0  # radi de la projeccio Web Mercator


def tessel_la(lat, lon, z):
    """Columna i fila de la tessel·la que conte el punt."""
    n = 2 ** z
    x = int((lon + 180.0) / 360.0 * n)
    y = int((1.0 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2.0 * n)
    return x, y


def rectangle(x, y, z):
    """Rectangle de la tessel·la en metres (EPSG:3857): oest, sud, est, nord."""
    costat = 2 * math.pi * R / 2 ** z
    oest = -math.pi * R + x * costat
    nord = math.pi * R - y * costat
    return oest, nord - costat, oest + costat, nord


def adreca(sonda):
    """Adreca del tros de mapa que es demana per a una sonda."""
    lat, lon, z = sonda["punt"]
    x, y = tessel_la(lat, lon, z)
    if sonda["tipus"] == "wms":
        parametres = {
            "SERVICE": "WMS", "REQUEST": "GetMap", "VERSION": "1.3.0",
            "LAYERS": ",".join(sonda["capes"]), "STYLES": "",
            "CRS": "EPSG:3857",
            "BBOX": ",".join("%.3f" % v for v in rectangle(x, y, z)),
            "WIDTH": "256", "HEIGHT": "256",
            "FORMAT": sonda.get("format", "image/png"),
            "TRANSPARENT": "true" if sonda.get("transparent") else "false",
        }
        return sonda["url"] + urllib.parse.urlencode(parametres)
    return (sonda["url"].replace("{z}", str(z)).replace("{x}", str(x))
            .replace("{y}", str(y)))


def prova(sonda):
    """Demana el tros de mapa. Torna (be, explicacio)."""
    peticio = urllib.request.Request(adreca(sonda),
                                     headers={"User-Agent": AGENT})
    inici = time.time()
    try:
        with urllib.request.urlopen(peticio, timeout=TEMPS_MAXIM) as resposta:
            tipus = resposta.headers.get("Content-Type", "")
            cos = resposta.read()
    except urllib.error.HTTPError as error:
        return False, "el servidor respon amb l'error %d" % error.code
    except Exception as error:  # sense resposta, temps esgotat, certificat...
        return False, "no hi ha resposta (%s)" % type(error).__name__
    temps = time.time() - inici
    if not tipus.lower().startswith("image/"):
        return False, "no torna una imatge sino «%s»" % (tipus or "res")
    if len(cos) < sonda.get("min_bytes", 0):
        return False, ("torna una imatge buida o quasi (%d bytes; "
                       "se n'esperen %d o mes)" % (len(cos), sonda["min_bytes"]))
    return True, "%d bytes en %.1f s" % (len(cos), temps)


def passada(sondes):
    """Prova totes les sondes. Torna {id: (be, explicacio)}."""
    resultat = {}
    for sonda in sondes:
        resultat[sonda["id"]] = prova(sonda)
        time.sleep(0.5)  # sense presses: son servidors publics
    return resultat


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--espera", type=int, default=0,
                        help="segons abans de tornar a provar les que fallen")
    parser.add_argument("--informe", help="fitxer on s'escriu l'informe")
    opcions = parser.parse_args()

    carpeta = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(carpeta, "sondes.json"), encoding="utf-8") as f:
        sondes = json.load(f)["sondes"]

    resultat = passada(sondes)
    fallen = [s for s in sondes if not resultat[s["id"]][0]]
    if fallen and opcions.espera > 0:
        time.sleep(opcions.espera)
        resultat.update(passada(fallen))
        fallen = [s for s in sondes if not resultat[s["id"]][0]]

    linies = []
    if fallen:
        linies.append("**%d de %d fonts de mapa no responen bé.**"
                      % (len(fallen), len(sondes)))
    else:
        linies.append("Les %d fonts de mapa responen bé." % len(sondes))
    linies += ["", "| Font | Estat | Detall |", "| --- | --- | --- |"]
    for sonda in sondes:
        be, explicacio = resultat[sonda["id"]]
        linies.append("| %s (`%s`) | %s | %s |" % (
            sonda["nom"], sonda["id"], "Bé" if be else "**FALLA**", explicacio))
    if fallen:
        linies += ["", "Adreces provades de les que fallen:", ""]
        linies += ["- `%s`: %s" % (s["id"], adreca(s)) for s in fallen]
    informe = "\n".join(linies) + "\n"
    print(informe)
    if opcions.informe:
        with open(opcions.informe, "w", encoding="utf-8") as f:
            f.write(informe)
    return 1 if fallen else 0


if __name__ == "__main__":
    sys.exit(main())
