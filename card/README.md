# Magister School Card

De Magister School Card is de Lovelace-kaart voor de integratie
`magister_school`. De kaart wordt met de integratie meegeleverd en bij het
opstarten automatisch als dashboard-resource geregistreerd. Installeer de
gearchiveerde, losse kaartintegratie niet. Heb je die nog via HACS geïnstalleerd,
verwijder hem dan via **HACS → Frontend → Magister School Card → Remove**.

## Gebruiken

Voeg in Home Assistant een **handmatige kaart** toe en gebruik bijvoorbeeld:

```yaml
type: custom:magister-school-card
entity: sensor.magister_voornaam_achternaam
layout: auto
hide_layout_selector: true
show_widgets:
  - stats
  - schooltijden
  - volgende_schooldag
  - rooster_vandaag
  - huiswerk
  - cijfers
  - opdrachten
```

`entity` is de overzichtsensor van een kind. Vervang de voorbeeld-entity door
een sensor die jouw integratie heeft aangemaakt.

## Instellingen

| Optie | Standaard | Beschrijving |
|---|---|---|
| `entity` | — | Verplichte overzichtsensor van een kind. |
| `layout` | `auto` | Rasterindeling: `auto` of `grid-1` t/m `grid-6`. |
| `show_widgets` | standaardset | Widgets die worden getoond, in de opgegeven volgorde. |
| `hide_layout_selector` | `false` | Verberg de kolomkiezer in de kaart. |
| `hide_kind_info` | `false` | Verberg de naam-, klas- en profielinformatie. |
| `hide_boekingen` | `false` | Verberg lokaal- en groepsboekingen in de roosterwidgets. |
| `widget_height` | `400` | Standaardhoogte van widgets in pixels. |
| `widget_heights` | `{}` | Hoogte per widget; overschrijft `widget_height`. Gebruik `auto` of `none` voor de volledige inhoud zonder interne scrollbar. |
| `widget_columns` | — | Deel widgets handmatig in kolommen in; hiermee wordt de lay-outkiezer verborgen. |

De lay-outkiezer toont opties voor één, twee of drie kolommen en automatisch
indelen. `layout` accepteert daarnaast `grid-4`, `grid-5` en `grid-6` in de
configuratie.

### Widgetnamen

Gebruik deze namen in `show_widgets`, `widget_heights` of `widget_columns`:

`stats`, `schooltijden`, `week_schooltijden`, `volgende_schooldag`,
`volgende_les`, `rooster_vandaag`, `rooster_meta`, `rooster_morgen`,
`huiswerk`, `cijfers`, `voortgangscijfers`, `opdrachten`, `absenties`,
`wijzigingen`, `aanmeldingen`, `activiteiten`.

Voorbeeld van aangepaste hoogtes:

```yaml
widget_height: 400
widget_heights:
  stats: 180
  huiswerk: auto
```

### Handmatige kolommen

Gebruik `widget_columns` als je zelf bepaalt welke widgets in welke kolom
staan. Elke kolom bevat een lijst met widgetnamen:

```yaml
widget_columns:
  "1":
    - stats
    - rooster_vandaag
  "2":
    - huiswerk
    - cijfers
```

Als `widget_columns` is ingesteld, wordt de automatische lay-out en
`show_widgets` niet gebruikt.

## Boekingen verbergen

De integratie onderscheidt lessen (`les`), afspraken (`afspraak`) en
lokaal-/groepsboekingen (`boeking`). Boekingen zoals "Studie na school" of
"10 leerlingen" blijven standaard zichtbaar met een boekingslabel. Met
`hide_boekingen: true` verdwijnen ze uit `rooster_vandaag`, `rooster_meta` en
`rooster_morgen`; echte afspraken blijven zichtbaar.

## Ontwikkelen

De broncode staat in `src/magister-school-card.js`. Bewerk niet alleen de
gebouwde kaart in de integratie. Bouw vanuit deze map:

```powershell
npm ci
npm run build
```

De build schrijft de kaart naar
`../custom_components/magister_school/www/magister-school-card.js`.

De huidige les wordt automatisch gemarkeerd en de roosterlijst wordt ernaartoe
gescrold wanneer de widget zichtbaar wordt. Is er geen les bezig, dan kiest de
kaart de volgende afspraak van vandaag. De lijst kan niet verder scrollen dan
het einde van de inhoud. Bij leswisselingen terwijl de kaart open blijft, wordt
niet automatisch opnieuw gescrold.
