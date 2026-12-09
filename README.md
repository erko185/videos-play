# Videos Play

Lokálna appka na prehrávanie videí v prehliadači. Vložíš odkaz na stránku s videom, vyberieš zdroj a appka sama nájde video aj titulky a prehrá ich – s celou obrazovkou, nastaviteľnou veľkosťou titulkov a históriou pozretých dielov.

Appka beží len u teba na počítači (http://127.0.0.1:8790), nikam sa nepublikuje a videá nesťahuje na disk – prehrávajú sa priamo zo servera zdroja.

---

## 1. Požiadavky

- macOS
- `python3` (na Macu je; overíš príkazom `python3 --version`, stačí verzia 3.9 a novšia)
- prehliadač (Chrome, Safari, …)

Žiadne ďalšie balíčky ani inštalácia nie sú potrebné.

---

## 2. Spustenie appky

### Možnosť A – dvojklikom (najjednoduchšie)

1. Vo Finderi otvor priečinok `~/projects/videos-play`
   (Finder → v menu **Prejsť** → **Prejsť na priečinok…** → napíš `~/projects/videos-play` → Enter).
2. Dvojklikni na **`Videos Play.app`**.
3. Appka sa spustí na pozadí a do 1–2 sekúnd sa otvorí v prehliadači na adrese **http://127.0.0.1:8790**.

Ak už appka beží, dvojklik ju len znova otvorí v prehliadači.

**Tip – mať ju po ruke:**
- pretiahni `Videos Play.app` do **Docku** (spúšťaš jedným klikom), alebo
- skopíruj ju do priečinka **Aplikácie** – potom ju nájdeš aj cez Spotlight (Cmd+medzerník → „Videos Play“).
  Pri kopírovaní mimo projektu podrž **Cmd+Option** pri ťahaní, aby vznikol **alias** – appka musí ostať v priečinku projektu.

> Ak by macOS pri prvom spustení hlásil, že appku nemôže otvoriť: pravý klik na `Videos Play.app` → **Otvoriť** → **Otvoriť**. Stačí to urobiť raz.

### Možnosť B – z terminálu

Príkaz `videos-play` funguje odkiaľkoľvek (je prelinkovaný v `~/.local/bin`).

```bash
videos-play
```

Spustí appku (ak nebeží) a otvorí ju v prehliadači.

```bash
videos-play https://prehrajto.cz/iseleve-05-cztitulky/649f554d8bd7c
```

Spustí appku a rovno načíta zadané video.

Ak by príkaz `videos-play` nebol nájdený, spusti ho priamo z projektu:

```bash
~/projects/videos-play/videos-play
```

alebo ho znova prelinkuj:

```bash
ln -sf ~/projects/videos-play/videos-play ~/.local/bin/videos-play
```

---

## 3. Vypnutie appky

Appka beží na pozadí aj po zatvorení karty v prehliadači. Vypneš ju:

### Možnosť A – dvojklikom

Dvojklikni na **`Videos Play – Stop.app`** v priečinku `~/projects/videos-play`. Appka sa vypne a vpravo hore sa ukáže notifikácia „Videos Play zastavená“ (alebo „Videos Play nebeží“, ak už bola vypnutá).

Aj túto ikonu si môžeš pretiahnuť do **Docku** vedľa `Videos Play.app` – zapínanie aj vypínanie potom budeš mať na jeden klik.

### Možnosť B – z terminálu

```bash
videos-play stop
```

## 4. Všetky príkazy

| Príkaz | Čo urobí |
|---|---|
| `videos-play` | spustí appku (ak nebeží) a otvorí ju v prehliadači |
| `videos-play <odkaz>` | spustí appku a rovno načíta video z odkazu |
| `videos-play start` | len spustí appku na pozadí, prehliadač neotvára |
| `videos-play stop` | vypne appku |
| `videos-play restart` | vypne a znova spustí (napr. po úprave kódu) |
| `videos-play status` | ukáže, či appka beží a na akej adrese |
| `videos-play log` | priebežne zobrazuje log servera (ukončíš Ctrl+C) |
| `videos-play help` | vypíše nápovedu |

Iný port (ak je 8790 obsadený):

```bash
VIDEOS_PLAY_PORT=8800 videos-play
```

---

## 5. Ako prehrať video

1. Spusti appku (kapitola 2).
2. V rozbaľovacom zozname vľavo vyber **zdroj** – napr. **Přehraj.to**.
3. Do políčka vlož **odkaz na stránku s videom**, napr.
   `https://prehrajto.cz/iseleve-05-cztitulky/649f554d8bd7c`
4. Klikni **Načítať** (alebo Enter).
5. Video sa načíta; CZ titulky sa zapnú automaticky, ak sú k dispozícii.

Pod prehrávačom vidíš názov, dĺžku a **dokedy platí odkaz** na video. Odkazy zo zdrojov platia obmedzený čas (zvyčajne asi deň). Keď vyprší, appka to oznámi – stačí znova kliknúť **Načítať** alebo na diel v histórii.

### Ovládanie prehrávača

Panel vpravo hore v prehrávači (ukáže sa, keď prejdeš myšou nad video):

- **kvalita** – ak zdroj ponúka viac rozlíšení
- **titulky** – Čeština / English / Bez titulkov
- **A− / A+** – zmenšiť / zväčšiť titulky (veľkosť si appka pamätá)
- **⛶** – celá obrazovka

Prehrávač sa ovláda aj klávesmi – pozri kapitolu **6. Klávesové skratky**.

> Celú obrazovku zapínaj klávesom `F`, dvojklikom alebo tlačidlom ⛶ v paneli – vtedy ostane viditeľný aj panel s titulkami. Ikona celej obrazovky v spodnej lište prehrávača zväčší len samotné video (klávesy však fungujú aj tak).

### História

V časti **Naposledy pozerané** sú diely, ktoré si pozeral, aj s miestom, kde si skončil. Klik na diel ho načíta znova (s novým odkazom) a pokračuje od tej pozície. **Vymazať** históriu zmaže. História sa ukladá v prehliadači.

Odkaz na konkrétne video sa dá uložiť aj ako záložka – adresa v prehliadači po načítaní obsahuje zdroj aj odkaz (`http://127.0.0.1:8790/?source=prehrajto&url=…`).

---

## 6. Klávesové skratky

Skratky fungujú, keď je načítané video a kurzor nie je v políčku na odkaz (stačí kliknúť na video).

### Prehrávač

| Skratka | Akcia |
|---|---|
| `F` | celá obrazovka zap/vyp |
| dvojklik na video | celá obrazovka zap/vyp |
| `Esc` | ukončí celú obrazovku |
| `medzerník` | pauza / prehrávanie |
| `→` | posun o 10 s dopredu |
| `←` | posun o 10 s dozadu |
| `+` (alebo `=`) | väčšie titulky |
| `−` | menšie titulky |
| `C` | titulky zap/vyp |

### Formulár

| Skratka | Akcia |
|---|---|
| `Cmd+V` v políčku na odkaz | vloží skopírovaný odkaz |
| `Enter` v políčku na odkaz | načíta video (to isté ako tlačidlo **Načítať**) |
| `Tab` | prechod medzi zdrojom, odkazom a tlačidlom |

### Prehliadač a Mac

| Skratka | Akcia |
|---|---|
| `Cmd+R` | obnoví stránku (napr. po `videos-play restart`) |
| `Cmd+D` | uloží aktuálne video ako záložku |
| `Cmd+L` | označí adresu stránky (na skopírovanie odkazu) |
| `Cmd+W` | zatvorí kartu (appka beží ďalej, vypne ju `videos-play stop`) |
| `Cmd+medzerník` → „Videos Play“ | spustí appku cez Spotlight (ak je v Aplikáciách) |

### Terminál

| Skratka / príkaz | Akcia |
|---|---|
| `videos-play` | spustí a otvorí appku |
| `videos-play stop` | vypne appku |
| `Ctrl+C` | ukončí sledovanie logu (`videos-play log`) |

---

## 7. Podporované zdroje

| Zdroj | id | Príklad odkazu |
|---|---|---|
| Přehraj.to | `prehrajto` | https://prehrajto.cz/iseleve-05-cztitulky/649f554d8bd7c |
| Bombuj | `bombuj` | https://serialy.bombuj.si/serial/dexter-vzkriseni-2025-2x6 |

Bombuj je len rozcestník – samotné video je na externých hostingoch. Appka skúsi všetky podporované (Streamtape, VOE) naraz a každý nájdený ponúkne v zozname **kvalita** (napr. „Streamtape“, „VOE 720p“). Keď jeden nejde, prepni na druhý. Filemoon a prehrávače len pre VIP sa nepoužívajú.

---

## 8. Riešenie problémov

**Appka sa neotvorí / prehliadač ukáže „stránka nedostupná“**
- `videos-play status` – beží appka?
- `videos-play restart`
- ak štart zlyhá, vypíšu sa posledné riadky logu; celý log je v `.run/server.log`

**„Nepodarilo sa stiahnuť … CERTIFICATE_VERIFY_FAILED“** – Python nevidí certifikáty. Appka si ich berie zo systému (`/etc/ssl/cert.pem`); ak chyba pretrváva, spusti `videos-play restart`, prípadne pre Python z python.org dvojklik na `/Applications/Python 3.x/Install Certificates.command`.

**Port 8790 je obsadený** – spusti na inom porte: `VIDEOS_PLAY_PORT=8800 videos-play`

**„Video sa nepodarilo prehrať“** – odkaz na video vypršal; klikni znova **Načítať**.

**„Na stránke som nenašiel video“** – súbor na zdroji mohol byť zmazaný alebo zdroj zmenil svoju stránku (treba upraviť súbor zdroja v `sources/`).

**Chrome sa neotvorí, aj keď ho spúšťaš** – na pozadí môže visieť neviditeľný (headless) Chrome od iného nástroja. Ukonči ho:
```bash
pkill -f "Google Chrome.*--headless"
```

---

## 9. Štruktúra projektu

```
videos-play/
├── Videos Play.app         zapnutie appky na dvojklik
├── Videos Play – Stop.app  vypnutie appky na dvojklik
├── videos-play             ovládací skript (start/stop/status/…)
├── app.py               lokálny server (API + webové rozhranie)
├── sources/             zdroje videí
│   ├── base.py          spoločné triedy (Source, Video, Stream, Subtitle)
│   ├── prehrajto.py     zdroj Přehraj.to
│   ├── bombuj.py        zdroj Bombuj (hostingy Streamtape, VOE)
│   └── __init__.py      zoznam registrovaných zdrojov
├── static/              webové rozhranie (index.html, app.js, style.css)
└── .run/                PID a log bežiaceho servera (vzniká automaticky)
```

API servera:

- `GET /api/sources` – zoznam zdrojov
- `POST /api/resolve` s `{"source": "prehrajto", "url": "…"}` – nájde video a titulky
- `GET /api/subtitle?source=…&url=…` – titulky cez appku (povolené len z CDN daného zdroja)

## 10. Pridanie nového zdroja

1. Vytvor `sources/<nazov>.py` s triedou odvodenou od `Source`:
   - `id`, `name`, `example` – identifikátor, názov v zozname, príklad odkazu
   - `page_hosts` – domény stránok, z ktorých sa prijímajú odkazy
   - `media_hosts` – domény, z ktorých sa smú sťahovať titulky
   - `resolve(url) -> Video` – stiahne stránku (`self.fetch`) a vráti video, titulky a názov
2. Zaregistruj ho v `sources/__init__.py` v n-tici `SOURCES`.
3. `videos-play restart` – nový zdroj sa objaví v rozbaľovacom zozname.
