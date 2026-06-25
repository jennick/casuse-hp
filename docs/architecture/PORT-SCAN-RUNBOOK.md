# CASUSE-HP Port Scan Runbook

Status: read-only controleprocedure.  
Doel: lokale WORK-map, UAT-repo en UAT-runtime objectief vergelijken met de poortmatrix.

## Veiligheidsregels

Deze procedure mag alleen read-only acties uitvoeren.

Tijdens deze controle worden geen containers gestart, gestopt, herbouwd of verwijderd. Er worden ook geen branches geforceerd bijgewerkt en er worden geen runtime-bestanden overschreven.

Toegestane acties in deze procedure:

- huidige Git-branch lezen;
- huidige commit lezen;
- Git working-tree status lezen;
- Docker-containerlijst lezen;
- effectieve Docker Compose-configuratie uitlezen;
- read-only poortscan uitvoeren;
- scanoutput onder `var/port-scan/` opslaan.

## 1. Lokale scan uitvoeren

Windows PowerShell:

```powershell
cd C:\dev\casuse\_work\casuse-hp

python tools/ports/scan_ports.py --root . --label local --out-dir var/port-scan

New-Item -ItemType Directory -Force var/port-scan | Out-Null

git branch --show-current > var/port-scan/local-git.txt
git rev-parse HEAD >> var/port-scan/local-git.txt
git status --short >> var/port-scan/local-git.txt
```

Verwachte output:

```text
var/port-scan/local-ports.json
var/port-scan/local-ports.md
var/port-scan/local-git.txt
```

## 2. UAT repo scan uitvoeren

UAT server:

```bash
cd /opt/casuse-hp/repo

mkdir -p var/port-scan

python3 tools/ports/scan_ports.py --root . --label uat-repo --out-dir var/port-scan

git branch --show-current > var/port-scan/uat-git.txt
git rev-parse HEAD >> var/port-scan/uat-git.txt
git status --short >> var/port-scan/uat-git.txt
```

Verwachte output:

```text
var/port-scan/uat-repo-ports.json
var/port-scan/uat-repo-ports.md
var/port-scan/uat-git.txt
```

## 3. UAT runtime scan uitvoeren

UAT server:

```bash
cd /opt/casuse-hp/repo

mkdir -p var/port-scan

docker ps --format 'table {{.Names}}\t{{.Image}}\t{{.Ports}}\t{{.Status}}' > var/port-scan/uat-docker-ps.txt

docker compose config > var/port-scan/uat-compose-effective.yml
```

Verwachte output:

```text
var/port-scan/uat-docker-ps.txt
var/port-scan/uat-compose-effective.yml
```

## 4. Interpretatie

### GitHub versus local

Controleer:

- branchnaam;
- commit SHA;
- lokale wijzigingen;
- poorten in `local-ports.md`.

### GitHub versus UAT repo

Controleer:

- branchnaam;
- commit SHA;
- UAT working-tree status;
- poorten in `uat-repo-ports.md`.

### UAT repo versus UAT runtime

Controleer:

- draait iedere service uit compose ook echt;
- draaien er containers die niet meer in compose staan;
- heeft `docker ps` andere poorten dan `docker compose config`;
- zijn Mailpit/MailHog en app-hosts correct gescheiden.

## 5. Conflictregels

Een hostpoortconflict is kritiek wanneer:

- twee verschillende services dezelfde hostpoort claimen;
- een oude service nog draait op een poort die voor een nieuwe module gereserveerd is;
- local en UAT een andere module op dezelfde poort gebruiken;
- een module in UAT-runtime actief is maar in GitHub niet meer bestaat.

## 6. Deprecated-candidate regels

Een module mag alleen als verouderd worden gemarkeerd wanneer minimaal dit gecontroleerd is:

- geen actieve container in UAT-runtime;
- geen actieve modulekaart in Core;
- geen reverse proxy/Cloudflare host die ernaar verwijst;
- geen databasevolume met productiedata;
- geen imports vanuit andere modules;
- geen API-calls vanuit frontend of backend;
- geen env-variabelen of service-auth afhankelijkheden.

Deprecated betekent niet automatisch verwijderen.

## 7. Bestanden die naar analyse moeten

Plak of upload na de scan minstens:

```text
var/port-scan/local-ports.md
var/port-scan/local-git.txt
var/port-scan/uat-repo-ports.md
var/port-scan/uat-git.txt
var/port-scan/uat-docker-ps.txt
var/port-scan/uat-compose-effective.yml
```

Daarna kan de definitieve matrix worden aangevuld met:

- bevestigde poorten;
- runtime-drift;
- oude modules;
- ontbrekende modules;
- poortconflicten;
- gereserveerde poorten voor CNC en toekomstige modules.
