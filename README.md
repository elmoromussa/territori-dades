# territori-dades

Fitxers de topònims que baixa l'app **Territori** (Android, `com.panograma.territori`).

| Fitxer | Què porta |
| --- | --- |
| `index.json` | Llista de fitxers disponibles, amb la versió de les dades, el pes i la suma SHA-256 de cadascun |
| `estat.json` | Estat dels serveis de mapes: avisos per als usuaris i correccions de fonts de mapa (vegeu «Fitxer d'estat») |
| `tot.sqlite.gz` | Tots els topònims en un sol fitxer (566.076): País Valencià, Catalunya, Illes Balears, Franja de Ponent, Catalunya Nord, Andorra, l'Alguer i el Carxe |

És una base SQLite comprimida amb gzip. L'app en comprova la suma SHA-256 abans d'instal·lar-la.

Versió de les dades: **2026.12.12**. Porta els mateixos topònims que la 2026.12.10 i els senders senyalitzats (taula `sender`: 1.516 senders GR, PR, SL i altres), amb els codis i els noms nets. Les versions anteriors són a l'historial del repositori (2026.12.11, canvi `a049145`; 2026.12.10, canvi `7022290`) i la 2026.12.9, a l'etiqueta `dades-2026.12.9`.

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

Els topònims s'han classificat en deu categories i se'ls ha assignat un rang d'importància per a mostrar-los al mapa; els noms i les posicions són els de les fonts.
- **Senders senyalitzats:** Xarxa de senders de la Comunitat Valenciana (© Generalitat Valenciana, CC BY 4.0); cercador de senders i tracks de la FEMECV (senders.femecv.com); rutes de senderisme d'OpenStreetMap (© Col·laboradors d'OpenStreetMap, ODbL).

## Com es generen

Amb el programa `tools/dades/empaqueta.py` del repositori de l'app, a partir dels nomenclàtors oficials. No s'editen a mà.

## Vigilant dels mapes

La carpeta `vigilant/` no són dades de l'app: és una comprovació diària dels serveis de mapes que l'app usa (ICV, IGN, ICGC, IDEIB, IGN de França, Govern d'Andorra, INGV i OpenStreetMap). El programa `vigilant/sonda.py` demana a cada font un tros de mapa conegut (la llista és a `vigilant/sondes.json`) i comprova que torna una imatge de veres. S'executa cada dia a GitHub (`.github/workflows/vigilant.yml`); si una font falla dos vegades seguides, s'obri una incidència en este repositori, i es tanca sola quan tot torna a respondre.

També es pot executar en un ordinador, amb Python i res més: `python vigilant/sonda.py`.

## Fitxer d'estat

`estat.json` **s'escriu a mà** (a diferència d'`index.json`). L'app el consulta en obrir-se, com a molt una vegada al dia, i permet arreglar una font de mapa sense publicar una versió nova. Si no val o no arriba, l'app fa com si no existira.

```json
{
  "esquema": 1,
  "app_actual": "3.0.2",
  "app_minima": "3.0.0",
  "avisos": [
    {"id": "icv-2027-01", "text": "L'ICV fa manteniment fins dilluns: el Topogràfic pot fallar al País Valencià.", "fins": "2027-01-18"}
  ],
  "fonts": [
    {"id": "topo.icv", "estat": "apagada", "text": "El mapa de l'ICV no està disponible.", "app_fins": "3.0.1"},
    {"id": "orto1956.ign", "url": "https://www.ign.es/wms/pnoa-historico-nou?", "capes": ["AMS_1956-1957"], "app_fins": "3.0.1"},
    {"id": "orto.pnoa", "url": "https://www.ign.es/wmts/pnoa-nou?...&tilematrix={z}&tilerow={y}&tilecol={x}", "max_zoom": 20}
  ]
}
```

- `fonts`: correccions de fonts que l'app ja coneix (els identificadors són els de `vigilant/sondes.json`, menys `senders`). `"estat": "apagada"` fa que no es demane i es pinte la següent de la capa. `"url"` li canvia l'adreça: amb `"capes"` és un WMS (l'adreça acaba en `?`); sense, són tessel·les i ha de portar `{z}`, `{x}` i `{y}`. `"text"` és el que veu l'usuari.
- `avisos`: cada avís es mostra una vegada. `des_de` i `fins` són dies, tots dos inclosos.
- `app_des_de` i `app_fins`, en qualsevol entrada: per a quines versions de l'app val.
- **Només adreces `https` de servidors dels organismes que l'app ja usa.** Qualsevol altra s'ignora.

Abans de publicar un canvi: `python vigilant/valida_estat.py`. GitHub ho comprova també a cada canvi (`.github/workflows/estat.yml`). Si es canvia una adreça, cal canviar-la també a `vigilant/sondes.json` perquè el vigilant prove la nova.
