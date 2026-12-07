# territori-dades

Fitxers de topònims que baixa l'app **Territori** (Android, `com.panograma.territori`).

| Fitxer | Què porta |
| --- | --- |
| `index.json` | Llista de fitxers disponibles, amb la versió de les dades, el pes i la suma SHA-256 de cadascun |
| `pv.sqlite.gz` | País Valencià: 125.546 topònims |
| `and.sqlite.gz` | Andorra: 2.938 topònims |

Cada fitxer de territori és una base SQLite comprimida amb gzip. L'app en comprova la suma SHA-256 abans d'instal·lar-lo.

Versió de les dades: **2026.12**.

## Fonts i llicències

- **País Valencià:** Nomenclàtor Toponímic Valencià. © Institut Cartogràfic Valencià, Generalitat. CC BY 4.0.
- **Andorra:** Nomenclàtor d'Andorra. Govern d'Andorra.

Els topònims s'han classificat en nou categories i se'ls ha assignat un rang d'importància per a mostrar-los al mapa; els noms i les posicions són els de les fonts.

## Com es generen

Amb el programa `tools/dades/empaqueta.py` del repositori de l'app, a partir dels nomenclàtors oficials. No s'editen a mà.
