# CASUSE-HP Port Matrix

Laatste verificatie: 2026-06-26  
Status: initiele inventaris. Nog te vergelijken met local en UAT-runtime.

## Doel

Deze poortmatrix is de centrale bron voor hostpoorten, containerpoorten, modulepoorten, runtime-poorten en toekomstige reserveringen binnen CASUSE-HP.

Deze matrix voorkomt:

- dubbele hostpoorten;
- oude modules die per ongeluk blijven draaien;
- nieuwe modules zonder gereserveerde range;
- verschillen tussen GitHub, lokale WORK-map en UAT-runtime;
- onduidelijke poortkeuzes voor nieuwe modules zoals CNC.

## Statuscodes

| Status | Betekenis |
|---|---|
| `CONFIRMED_GITHUB` | Bevestigd in GitHub compose/config. |
| `USER_SUPPLIED` | Aangeleverd door Jennick; nog te valideren tegen local/UAT wanneer dit afwijkt van GitHub. |
| `CONFIRMED_LOCAL` | Bevestigd in lokale WORK-map of lokale runtime. |
| `CONFIRMED_UAT_REPO` | Bevestigd in de UAT-repo op de server. |
| `CONFIRMED_UAT_RUNTIME` | Bevestigd via draaiende UAT-containers. |
| `PLANNED` | Gepland maar nog niet actief. |
| `RESERVED` | Gereserveerd voor toekomstige module. |
| `DEPRECATED_CANDIDATE` | Mogelijk oud of te vervangen. Niet verwijderen zonder controle. |
| `CHECK_UAT_REPLACEMENT` | Vergelijken met UAT-runtime, mogelijk vervangen door andere service. |
| `PORT_DRIFT_TO_CHECK` | Verschil tussen aangeleverde matrix en GitHub/local/UAT. Eerst controleren, niet blind wijzigen. |
| `CONFLICT` | Poortconflict gevonden. |
| `UNKNOWN` | Nog niet bevestigd. |

## Aangeleverde modulematrix

Bron: aangeleverd door Jennick op 2026-06-26.  
Deze tabel wordt gebruikt als gewenste/actuele werkmatrix, maar afwijkingen tegenover GitHub blijven expliciet zichtbaar tot local/UAT zijn gescand.

| Module/service | Backend hostpoort | Frontend hostpoort | Database hostpoort | Status | Opmerking |
|---|---:|---:|---:|---|---|
| Verkoop | 20030 | 20040 | 20031 | `USER_SUPPLIED` / `CONFIRMED_GITHUB` | Komt overeen met GitHub `docker-compose.yml`. |
| Website | 20050 | 20060 | 20051 | `USER_SUPPLIED` / `PORT_DRIFT_TO_CHECK` | Aangeleverd backend `20050`; GitHub `main` toont backend hostpoort `20052`. Local/UAT bevestigen vóór wijziging. |
| Inventaries | 20070 | 20080 | 20071 | `USER_SUPPLIED` / `CONFIRMED_GITHUB` / `DEPRECATED_CANDIDATE` | Naam/functie controleren. Mogelijk oude skeleton of verkeerd gespelde module. |
| Facturatie | 20100 | 20110 | 20101 | `USER_SUPPLIED` / `CONFIRMED_GITHUB` / `DEPRECATED_CANDIDATE` | Actuele status controleren tegen UAT. |
| Magazijn | 20120 | 20130 | 20121 | `USER_SUPPLIED` / `CONFIRMED_GITHUB` / `DEPRECATED_CANDIDATE` | Actuele status controleren tegen UAT. |
| Productie | 20140 | 20150 | 20141 | `USER_SUPPLIED` / `CONFIRMED_GITHUB` / `DEPRECATED_CANDIDATE` | Mogelijke overlap met latere Productie/CNC/MES-laag. |
| Overzicht-modules | 20160 | 20162 | 20161 | `USER_SUPPLIED` / `CONFIRMED_GITHUB` / `DEPRECATED_CANDIDATE` | Mogelijke overlap met Core/module registry. |

## Bevestigde GitHub main poorten

Bron: `docker-compose.yml` op GitHub `main`.

| Module/service | Backend hostpoort | Frontend hostpoort | Database hostpoort | Extra | Status | Opmerking |
|---|---:|---:|---:|---|---|---|
| Core | 20010 | 20020 | 20011 | - | `CONFIRMED_GITHUB` | Hoofdprogramma/control-plane. Niet opgenomen in aangeleverde modulelijst, maar wel actief in compose. |
| Verkoop | 20030 | 20040 | 20031 | - | `CONFIRMED_GITHUB` | Sales-module. |
| Website | 20052 | 20060 | 20051 | MailHog UI 20053 | `CONFIRMED_GITHUB` / `PORT_DRIFT_TO_CHECK` | GitHub `main` gebruikt backend hostpoort `20052`; aangeleverde matrix zegt `20050`. |
| Inventaries | 20070 | 20080 | 20071 | - | `CONFIRMED_GITHUB` / `DEPRECATED_CANDIDATE` | Naam/functie controleren. Mogelijk oude skeleton of verkeerd gespelde module. |
| Facturatie | 20100 | 20110 | 20101 | - | `CONFIRMED_GITHUB` / `DEPRECATED_CANDIDATE` | Actuele status controleren tegen UAT. |
| Magazijn | 20120 | 20130 | 20121 | - | `CONFIRMED_GITHUB` / `DEPRECATED_CANDIDATE` | Actuele status controleren tegen UAT. |
| Productie | 20140 | 20150 | 20141 | - | `CONFIRMED_GITHUB` / `DEPRECATED_CANDIDATE` | Mogelijke overlap met latere Productie/CNC/MES-laag. |
| Overzicht-modules | 20160 | 20162 | 20161 | - | `CONFIRMED_GITHUB` / `DEPRECATED_CANDIDATE` | Mogelijke overlap met Core/module registry. |
| AI-tools | 20170 | - | - | - | `CONFIRMED_GITHUB` | Tool/backend service. Niet opgenomen in aangeleverde modulelijst, maar wel actief in compose. |

## Vastgestelde afwijkingen

| Onderwerp | Aangeleverde matrix | GitHub main compose | Status | Actie |
|---|---:|---:|---|---|
| Website backend hostpoort | 20050 | 20052 | `PORT_DRIFT_TO_CHECK` | Local/UAT-runtime uitlezen. Niet blind aanpassen. |

## Bekend uit projectstand, nog te bevestigen

Deze tabel is niet definitief. Alles hieronder moet bevestigd worden met local/UAT-scan.

| Module/service | Backend hostpoort | Frontend hostpoort | Database hostpoort | Extra | Status | Opmerking |
|---|---:|---:|---:|---|---|---|
| Geo | 21180 | 21190 | 21181 | - | `UNKNOWN` | Te bevestigen met local/UAT. |
| Documenten & Contracten | 44410 | 44420 | 44432 | 44440/44450 optioneel | `UNKNOWN` | Te bevestigen met local/UAT. |
| CASUSE AI Control | 57610 | 57620 | 57632 | MCP 57640 | `UNKNOWN` | Apart programma naast CASUSE-HP. |
| Verkoper-app | UNKNOWN | 20240 | UNKNOWN | - | `UNKNOWN` | BFF/backendpoort opnieuw bevestigen. |
| HR | UNKNOWN | UNKNOWN | UNKNOWN | - | `UNKNOWN` | UAT/local scannen. |
| Personeels-app | UNKNOWN | UNKNOWN | UNKNOWN | - | `UNKNOWN` | UAT/local scannen. |
| Catalogus | UNKNOWN | UNKNOWN | UNKNOWN | - | `UNKNOWN` | UAT/local scannen. |
| Product-Engine | UNKNOWN | UNKNOWN | UNKNOWN | - | `UNKNOWN` | UAT/local scannen. |
| Configurator | UNKNOWN | UNKNOWN | UNKNOWN | - | `UNKNOWN` | UAT/local scannen. |
| Offerte | UNKNOWN | UNKNOWN | UNKNOWN | - | `UNKNOWN` | UAT/local scannen. |
| Pricing | UNKNOWN | UNKNOWN | UNKNOWN | - | `UNKNOWN` | UAT/local scannen. |
| Glas | UNKNOWN | UNKNOWN | UNKNOWN | - | `UNKNOWN` | UAT/local scannen. |

## Gereserveerde toekomstige poorten

Nieuwe bedrijfsmodules gebruiken bij voorkeur de 44xxx-range. Nieuwe modules worden niet gestart zonder opname in deze matrix.

| Module/service | Backend | Frontend | Database | Worker | Extra/internal gateway | Status |
|---|---:|---:|---:|---:|---:|---|
| CNC | 44510 | 44520 | 44532 | 44540 | 44550 | `RESERVED` |
| Platform Governance / Audit | 44610 | 44620 | 44632 | 44640 | 44650 | `RESERVED` |
| Helpdesk / AI-documentatie | 44710 | 44720 | 44732 | 44740 | 44750 | `RESERVED` |

## Voorgestelde poortconventie voor nieuwe modules

| Onderdeel | Conventie |
|---|---:|
| Backend | moduleblok + 10 |
| Frontend | moduleblok + 20 |
| Database | moduleblok + 32 |
| Worker / queue | moduleblok + 40 |
| Internal gateway / machine / MCP | moduleblok + 50 |
| Metrics/debug, alleen intern | moduleblok + 60 |

Voorbeeld CNC:

| Onderdeel | Poort |
|---|---:|
| CNC backend | 44510 |
| CNC frontend | 44520 |
| CNC database | 44532 |
| CNC worker/export service | 44540 |
| CNC machine-gateway, intern-only | 44550 |

## Regels

1. Geen nieuwe module zonder opname in deze matrix.
2. Geen hostpoort hergebruiken zonder expliciete migratiebeslissing.
3. Geen directe UAT-runtime wijziging zonder vergelijking met GitHub en lokale WORK-map.
4. `DEPRECATED_CANDIDATE` betekent niet verwijderen; eerst controleren of containers, data, volumes, imports, routes of module-registraties nog bestaan.
5. UAT-runtime is leidend voor wat echt draait; GitHub is leidend voor wat als broncode bedoeld is; verschillen worden als drift gemarkeerd.
6. Aangeleverde poorten met `PORT_DRIFT_TO_CHECK` worden niet automatisch in compose aangepast zonder local/UAT-bewijs.

## Te vergelijken bronnen

| Bron | Pad / commando | Doel |
|---|---|---|
| GitHub | `docker-compose.yml`, infra/config-bestanden | Broncode-poorten |
| Local | `C:\dev\casuse\_work\casuse-hp` | Lokale WORK-map |
| UAT repo | `/opt/casuse-hp/repo` | UAT-broncode |
| UAT runtime | `docker ps`, `docker compose config` | Effectief draaiende containers en poorten |

## Volgende scan-output

De scan-output wordt verwacht onder:

```text
var/port-scan/
```

Verwachte bestanden:

```text
local-ports.json
local-ports.md
local-git.txt
uat-repo-ports.json
uat-repo-ports.md
uat-git.txt
uat-docker-ps.txt
uat-compose-effective.yml
```
