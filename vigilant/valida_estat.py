# -*- coding: utf-8 -*-
"""Comprova que estat.json es pot publicar.

Aplica les mateixes normes que l'app Territori (lib/layers/remote_state.dart):
si aci dona un error, l'app ignoraria l'entrada o el fitxer sencer.

Us:  python valida_estat.py [estat.json]
"""
import datetime
import json
import os
import re
import sys
import urllib.parse

DOMINIS = ["gva.es", "ign.es", "idee.es", "scne.es", "icgc.cat", "caib.es",
           "govern.ad", "geopf.fr", "ingv.it", "openstreetmap.org"]
VERSIO = re.compile(r"^\d+(\.\d+){0,2}$")
DIA = re.compile(r"^\d{4}-\d{2}-\d{2}$")
ID_AVIS = re.compile(r"^[a-z0-9._-]{1,40}$")
PES_MAXIM = 50000


def adreca_permesa(url):
    u = urllib.parse.urlsplit(url)
    if u.scheme != "https" or not u.hostname:
        return False
    if u.username or u.password or u.port:
        return False
    host = u.hostname.lower()
    return any(host == d or host.endswith("." + d) for d in DOMINIS)


def versions(entrada, on, errors):
    for clau in ("app_des_de", "app_fins"):
        v = entrada.get(clau)
        if v is not None and not (isinstance(v, str) and VERSIO.match(v)):
            errors.append("%s: «%s» ha de ser una versio com 3.0.1" % (on, clau))


def dia(entrada, clau, on, errors):
    v = entrada.get(clau)
    if v is None:
        return
    try:
        if not (isinstance(v, str) and DIA.match(v)):
            raise ValueError
        datetime.date.fromisoformat(v)
    except ValueError:
        errors.append("%s: «%s» ha de ser un dia com 2027-01-18" % (on, clau))


def valida(text, ids):
    errors = []
    if len(text.encode("utf-8")) > PES_MAXIM:
        return ["el fitxer pesa mes de %d bytes" % PES_MAXIM]
    try:
        dades = json.loads(text)
    except ValueError as error:
        return ["no es un JSON correcte: %s" % error]
    if not isinstance(dades, dict) or dades.get("esquema") != 1:
        return ["«esquema» ha de ser 1"]
    for clau in ("app_actual", "app_minima"):
        v = dades.get(clau)
        if v is not None and not (isinstance(v, str) and VERSIO.match(v)):
            errors.append("«%s» ha de ser una versio com 3.0.1" % clau)

    fonts = dades.get("fonts", [])
    if not isinstance(fonts, list) or len(fonts) > 50:
        errors.append("«fonts» ha de ser una llista de 50 entrades com a molt")
        fonts = []
    vistes = set()
    for i, f in enumerate(fonts):
        on = "fonts[%d]" % i
        if not isinstance(f, dict):
            errors.append("%s: ha de ser un objecte" % on)
            continue
        ident = f.get("id")
        on = "%s (%s)" % (on, ident)
        if ident not in ids:
            errors.append("%s: l'app no coneix esta font; les que coneix son a "
                          "vigilant/sondes.json" % on)
        if ident in vistes:
            errors.append("%s: la font ix dos vegades" % on)
        vistes.add(ident)
        versions(f, on, errors)
        estat = f.get("estat")
        if estat not in (None, "apagada"):
            errors.append("%s: «estat» nomes pot ser \"apagada\"" % on)
        url = f.get("url")
        if estat is None and url is None:
            errors.append("%s: cal «estat» o «url»" % on)
        if url is not None:
            if not isinstance(url, str) or not adreca_permesa(url):
                errors.append("%s: l'adreca ha de ser https i d'un servidor "
                              "dels organismes que l'app ja usa" % on)
            elif "capes" in f:
                capes = f["capes"]
                if (not isinstance(capes, list) or not capes or len(capes) > 10
                        or any(not isinstance(c, str) or not c for c in capes)):
                    errors.append("%s: «capes» ha de ser una llista de noms" % on)
                if not url.endswith("?"):
                    errors.append("%s: l'adreca d'un WMS ha d'acabar en «?»" % on)
            elif not all(k in url for k in ("{z}", "{x}", "{y}")):
                errors.append("%s: l'adreca de tessel·les ha de portar {z}, "
                              "{x} i {y}" % on)
            mz = f.get("max_zoom")
            if mz is not None and not (isinstance(mz, int) and 1 <= mz <= 22):
                errors.append("%s: «max_zoom» ha de ser un numero de l'1 al 22" % on)
        text_font = f.get("text", "")
        if not isinstance(text_font, str) or len(text_font) > 200:
            errors.append("%s: «text» ha de ser un text de 200 lletres com a molt" % on)

    avisos = dades.get("avisos", [])
    if not isinstance(avisos, list) or len(avisos) > 20:
        errors.append("«avisos» ha de ser una llista de 20 entrades com a molt")
        avisos = []
    vistos = set()
    for i, a in enumerate(avisos):
        on = "avisos[%d]" % i
        if not isinstance(a, dict):
            errors.append("%s: ha de ser un objecte" % on)
            continue
        ident = a.get("id")
        if not (isinstance(ident, str) and ID_AVIS.match(ident)):
            errors.append("%s: «id» ha de ser curt, en minuscules i sense espais" % on)
        elif ident in vistos:
            errors.append("%s: l'identificador «%s» ix dos vegades" % (on, ident))
        vistos.add(ident)
        t = a.get("text")
        if not (isinstance(t, str) and 0 < len(t.strip()) <= 300):
            errors.append("%s: «text» ha de tindre entre 1 i 300 lletres" % on)
        dia(a, "des_de", on, errors)
        dia(a, "fins", on, errors)
        versions(a, on, errors)
    return errors


def main():
    carpeta = os.path.dirname(os.path.abspath(__file__))
    cami = sys.argv[1] if len(sys.argv) > 1 else os.path.join(
        carpeta, "..", "estat.json")
    with open(os.path.join(carpeta, "sondes.json"), encoding="utf-8") as f:
        ids = {s["id"] for s in json.load(f)["sondes"]} - {"senders"}
    with open(cami, encoding="utf-8") as f:
        errors = valida(f.read(), ids)
    if errors:
        print("estat.json NO es pot publicar:")
        for e in errors:
            print(" - " + e)
        return 1
    print("estat.json es correcte.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
