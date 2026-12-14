# Geo-Verknüpfungstool

Webbasiertes Kartotool zum Einbinden beliebiger WMS/WFS-Dienste und zur Verknüpfung von Geoinformationen across layers.

## Funktionen

- **Basiskarten**: OpenStreetMap oder NRW DOP (Luftbild)
- **Layer-Verwaltung**: beliebige WMS/WFS-Dienste per URL, inkl. GetCapabilities-Abfrage und Layer-Auswahl; Sichtbarkeit, Transparenz, Reihenfolge
- **Standard-Katalog**: NRW DOP sowie WMS/WFS der Stadt Köln (Kommunale Gebietsgliederung, geoportal.stadt-koeln.de)
- **Verknüpfung (Join)**: räumlicher Join zwischen zwei WFS-Layern (schneidet / innerhalb / enthält / Abstand in m), Hervorhebung und Export der Ergebnisse
- **Abfrage**: Klick auf die Karte zeigt Attribute (WFS) bzw. GetFeatureInfo (WMS)
- **Messen**: Strecke und Fläche
- **Suche**: Ortssuche über Nominatim
- **Export**: GeoJSON und CSV für Layer- und Join-Ergebnisse

## Nutzung

Reines Frontend (OpenLayers + Turf über CDN), kein Backend nötig. Statisch hostbar, z. B. via GitHub Pages: `index.html` öffnen.
