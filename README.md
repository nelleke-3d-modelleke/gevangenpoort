# Gevangenpoort (Lievevrouwepoort), Bergen op Zoom - FreeCAD

<a href="https://nelleke-3d-modelleke.github.io/gevangenpoort/"><img src="https://raw.githubusercontent.com/nelleke-3d-modelleke/.github/main/profile/beeld/logo.png" align="right" width="130" alt="Nelleke 3D Modelleke"></a>

**[Vlieg rond dit model in je browser](https://nelleke-3d-modelleke.github.io/gevangenpoort/)**

![gevangenpoort](renders/veldzijde.png)


- `model/Gevangenpoort.FCStd` - model (mm, x = oost/stadszijde, y = noord, z = 0 straat = NAP + 5,6 m, 5 graden gedraaid t.o.v. RD).
- `scripts/bouw.sh` - bouwt het model opnieuw (ca. 10 s; FreeCAD moet draaien). OVERSCHRIJFT het FCStd: document eerst sluiten. Daarna in FreeCAD `scripts/inkleuren.py` draaien.
- `scripts/render.sh --camera veldzijde|stadszijde|lievevrouwestraat|zuidwest|noordwest|gevel|nis|lucht --zon richting,hoogte`; `proef.sh` = kleine proefrenders naast elkaar.
- `scripts/gereedschap.py` - gedeelde functies, overgenomen uit het Peperbus-model. `download.py` haalt de foto's op (herkomst/licentie: `referentie/commons.json`).
- Herhaalde onderdelen zijn een keer getekend (`0 Onderdelen`) en als koppeling geplaatst.

## Herkomst maten
- Laserhoogtemeting AHN (0,5 m raster) en BAG-omtrek: torens, daken, nokken. Mediane afwijking per dakdeel 0,05-0,32 m (`python3 scripts/controle_hoogte.py scripts/lokaal`).
- Plattegrond DBNL met schaalstok (`referentie/dbnl_plattegrond.gif`): muren, doorgang, arkeltorens.
- Foto's (+-0,3 m): vensters, spleten, nissen, trapgevel, speklagen. Luiken: zwart-wit zigzag zoals op de foto's van rond de restauratie 2014-15 (daarvoor rood-wit).
- Aangenomen: plaats en vorm deur aanbouw, valhek (stand en afmeting), steenindeling (ook de lapplekken in de speklagen en de hoekblokken van de arkeltorens), beelden vereenvoudigd. Het interieur is niet gemodelleerd.

## Renders
- Buurpanden: echte bouwmassa's uit 3D BAG (3dbag.nl), `scripts/buurt.py` zet `scripts/lokaal/buurt_3dbag.json` om. Hun ramen en kleuren zijn verzonnen.
- Buurpanden, bomen, lantaarns, wolken, vocht- en verweringsvlekken zijn alleen aankleding in `render.py`; ze zitten niet in het FreeCAD-model. `--kaal` laat de aankleding weg, `--licht` regelt de belichting.
- `scripts/beelden.py`: de beelden als vloeiende vorm, vrij naar de foto's (geen scan).

## Licentie
[CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/deed.nl): vrij te gebruiken en aan te passen met naamsvermelding (*nelleke-3d-modelleke*), niet commercieel. Gemaakt met hulp van Claude.

Uitgezonderd zijn gegevens van anderen, die hun eigen voorwaarden houden: hoogtekaart AHN en BAG (open data), luchtfoto's PDOK (CC BY 4.0) en buurpanden 3DBAG (CC BY 4.0, 3D geoinformation / 3DGI).

De foto's in `referentie/` zijn niet opgenomen, omdat de rechten bij de makers liggen. Herkomst en licentie van de Commons-foto's staan in `referentie/commons.json`.

## Bijwerken
Het FreeCAD-bestand in `model/` is de bron. Na een push leest GitHub het opnieuw in en werkt het de [pagina op de site](https://nelleke-3d-modelleke.github.io/gevangenpoort/) bij, met de 3D-weergave. De beelden in `renders/` maak je zelf opnieuw met de [tooling](https://github.com/nelleke-3d-modelleke/tooling) (`scene`, daarna `render` of `renders`); FreeCAD en Blender zitten daarin. Let op: `bouw` maakt het model opnieuw uit de scripts en overschrijft wijzigingen die met de hand in FreeCAD zijn gedaan.
