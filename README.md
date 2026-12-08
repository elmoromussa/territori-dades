# territori-dades

Fitxers de topònims que baixa l'app **Territori** (Android, `com.panograma.territori`).

| Fitxer | Què porta |
| --- | --- |
| `index.json` | Llista de fitxers disponibles, amb la versió de les dades, el pes i la suma SHA-256 de cadascun |
| `tot.sqlite.gz` | Tots els topònims en un sol fitxer (566.076): País Valencià, Catalunya, Illes Balears, Franja de Ponent, Catalunya Nord, Andorra, l'Alguer i el Carxe |

És una base SQLite comprimida amb gzip. L'app en comprova la suma SHA-256 abans d'instal·lar-la.

Versió de les dades: **2026.12.9**.

## Fonts i llicències

- **País Valencià:** Nomenclàtor Toponímic Valencià. © Institut Cartogràfic Valencià, Generalitat. CC BY 4.0.
- **Catalunya:** Nomenclàtor de Catalunya (base de topònims). © Institut Cartogràfic i Geològic de Catalunya. CC BY 4.0.
- **Illes Balears:** Nomenclàtor Geogràfic de les Illes Balears. Govern de les Illes Balears.
- **Franja de Ponent:** Nomenclátor Geográfico de Aragón. Instituto Geográfico de Aragón.
- **Catalunya Nord:** BD TOPO. © IGN França. Licence Ouverte 2.0.
- **Andorra:** Nomenclàtor d'Andorra. Govern d'Andorra.
- **L'Alguer:** Istituto Geografico Militare (CC BY 4.0); Rafael Caria, «Toponomastica algherese» (1993); Regione Autonoma della Sardegna; col·laboradors d'OpenStreetMap (ODbL); Wikidata (CC0).
- **El Carxe:** Acadèmia Valenciana de la Llengua, «Toponímia dels Pobles Valencians: el Carxe» (2017); Nomenclátor Geográfico Básico de España, © Instituto Geográfico Nacional, CC BY 4.0.
- **Municipi i comarca:** calculats amb els límits municipals de l'Institut Cartogràfic Valencià, l'Institut Cartogràfic i Geològic de Catalunya, la IDEIB i l'Instituto Geográfico de Aragón.
- **Onomasticon Cataloniae:** per a uns 69.000 topònims el fitxer porta la referència (terme, volum, pàgina, columna i línia) del lloc on l'«Onomasticon Cataloniae» de Joan Coromines parla del nom, perquè l'app puga enllaçar la pàgina a la web de l'Institut d'Estudis Catalans (oncat.iec.cat). No porta text de l'obra ni el seu índex.

Els topònims s'han classificat en nou categories i se'ls ha assignat un rang d'importància per a mostrar-los al mapa; els noms i les posicions són els de les fonts.

## Com es generen

Amb el programa `tools/dades/empaqueta.py` del repositori de l'app, a partir dels nomenclàtors oficials. No s'editen a mà.

## Vigilant dels mapes

La carpeta `vigilant/` no són dades de l'app: és una comprovació diària dels serveis de mapes que l'app usa (ICV, IGN, ICGC, IDEIB, IGN de França, Govern d'Andorra, INGV i OpenStreetMap). El programa `vigilant/sonda.py` demana a cada font un tros de mapa conegut (la llista és a `vigilant/sondes.json`) i comprova que torna una imatge de veres. S'executa cada dia a GitHub (`.github/workflows/vigilant.yml`); si una font falla dos vegades seguides, s'obri una incidència en este repositori, i es tanca sola quan tot torna a respondre.

També es pot executar en un ordinador, amb Python i res més: `python vigilant/sonda.py`.
