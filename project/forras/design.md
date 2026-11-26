# DESIGN.md: Monochrome Cinematic UI System (+ játékos által választott akcentus)

> Egységes vizuális nyelv minden FiveM NUI felülethez: loading screen, HUD, pause menu, beállítások, admin / dashboard, garázs, bolt / dealership, multicharacter, impound, értesítések.
>
> Forrás: a referencia screenshotok vizuális nyelve (Montserrat, éles sarkok, áttetsző sötét felületek, súlykontrasztos nagybetűs címek, `//` elválasztó és saját dept-logó), **monokrómra hangolva**. A referencia pink akcentusa helyén a **játékos által választott UI akcentus** áll, amely alapból **fehér** (fehér kitöltés / inverzió). Az akcentus a UI minden fehér elemét színezi (szöveg, ikon, logó, vonal, HUD); a sötét felületek és a chat szövege nem változnak (2.5).

---

## 0. Gyors szabályok (agenteknek és code review-hoz)

Ha csak ezt a szekciót olvasod el, ezt a 12 szabályt tartsd be:

1. **A fehér = a játékos akcentusa.** A UI minden fehér eleme – szöveg, ikon, logó, vonal, rule, HUD-műszer – a játékos által választott akcentusszínt használja (alap `#FFFFFF`, 2.5). A sötét felületek, a fekete és a scrimek nem változnak; kivétel a chat szövege (mindig fehér). A hierarchiát továbbra is az átlátszóság, a betűsúly és az inverzió adja.
2. **Font:** Montserrat (300 / 500 / 600 / 700 / 800), helyi `woff2` fájlból, `latin-ext` készlettel (ő, ű).
3. **Sarkok:** `border-radius: 0` mindenhol. Kivétel csak a valódi körök (status ring, avatar).
4. **Aktív / kiválasztott állapot = akcentus-inverzió:** `--accent` háttér, rajta `--accent-contrast` (kontrasztfüggő fekete vagy fehér) szöveg és ikon. Alapértelmezésben ez fehér háttér + fekete szöveg.
5. **Címek súlykontraszttal:** `ÖVERFLÖD` (300) + `ENTITY XXR` (800), vagy `DEVELOPER` (800) + `MODE` (ghost).
6. **Elválasztó:** `//` halványan. **Márkajel:** a saját dept-logó; a korábbi három ferde csík helyett mindenütt ezt használjuk.
7. **Csoportosítás keret helyett függőleges vonallal** (3px rule) a blokk bal szélén, jobbra zárt blokknál a jobb szélén.
8. **Nincs `backdrop-filter`.** A játék elmosása kliens oldalon történik (DOF, screenblur). A NUI csak áttetsző sötét rétegeket, gradienst és drop shadow-t használ.
9. **Minden tartalom a safe area-n belül** (`5vw` vízszintesen, `6.5vh` függőlegesen).
10. **A képernyő közepe szabad**: ott a jármű, a karakter vagy a logó él. A UI a sarkokba és a szélekre kerül.
11. **Mozgás:** lassú, `expo-out`, nincs pattogás és túllövés. A kilépés rövidebb, mint a belépés.
12. **Nincs oktatósúgó vagy billentyű-jelölés a paneleken.** A bezárógomb × ikon, az ESC továbbra is bezár vagy visszalép, látható ESC-felirat nélkül. A címek, mezőcímkék, adatok, állapotok és szükséges hibajelzések maradnak; alapműködést magyarázó bekezdés, láblécsúgó és redundáns alcím nem jelenik meg. Tulajdonosi kivétel: a halálképernyő újraéledés-billentyűje (8.19).

---

## 1. Alapelvek

**Film, nem alkalmazás.** A játékvilág a főszereplő. A UI a képkocka szélén él, mint egy filmes felirat vagy stáblista: nagy, feszes, nagybetűs szedés, sok üres tér.

**A tipográfia a díszítés.** Nincs illusztráció, dekoratív gradient, üveghatás vagy glow. A karaktert a súlykontraszt, a méretkülönbség és a néhány visszatérő motívum hordozza.

**Egy hangos elem képernyőnként.** Minden nézetben pontosan egy hero elem van (pl. `POLICE #001`, `ENTITY XXR`, a logó, a karakter neve). Minden más csendes.

**Monokróm szemantika.** A figyelmeztetést és a hibát nem szín jelzi, hanem inverzió, pulzálás, ikon és szöveg (lásd 11. fejezet). A „fehér” itt mindig az akcentus: a jelentést a forma (inverzió, rule, outline, átlátszóság) hordozza, nem a szín.

**A UI monokróm (egy választható akcentussal), a világ nem feltétlenül.** HUD közben a játékvilág színes marad. Menükben, showcase-ben és multicharacternél a világ opcionálisan desaturálható és elmosható (10. fejezet).

**Ugyanaz a komponens mindenhol ugyanaz.** A bezárógomb és a mezők minden saját panelben azonos megjelenésűek.

---

## 2. Színek

### 2.1 Monokróm skála

| Token | Érték | Használat |
|---|---|---|
| `--mono-0` | `var(--accent-text)` (alap `#FFFFFF`) | elsődleges szöveg, aktív kitöltés, vonalak |
| `--mono-100` | `#D9D9D9` | ritka, világos másodlagos kitöltés |
| `--mono-300` | `#8A8A8A` | csak ahol az átlátszóság nem működik (pl. SVG export) |
| `--mono-600` | `#2E2E2E` | szilárd sötét felület, ha nem kell áttetszőség |
| `--mono-800` | `#141414` | modál háttér alap |
| `--mono-1000` | `#000000` | inverz szöveg és ikon, letterbox |

### 2.2 Szöveg (sötét / áttetsző háttéren)

| Token | Érték | Használat |
|---|---|---|
| `--text-primary` | `rgba(var(--accent-text-rgb),1)` | címek, értékek, aktív elemek |
| `--text-secondary` | `rgba(var(--accent-text-rgb),.62)` | leírás, másodlagos adat, inaktív tab hover |
| `--text-tertiary` | `rgba(var(--accent-text-rgb),.40)` | szekciócímek, label-ek (`SLOTS`, `PLATE`), `//` |
| `--text-disabled` | `rgba(var(--accent-text-rgb),.22)` | letiltott sor, vezető nullák |
| `--text-ghost` | `rgba(var(--accent-text-rgb),.12)` | ghost szó a címben (`MODE`) |
| `--text-inverse` | `var(--accent-contrast)` | szöveg az aktív (akcentus) kitöltésen; alapból `#000000` |

### 2.3 Felületek

| Token | Érték | Használat |
|---|---|---|
| `--surface-0` | `rgba(0,0,0,.35)` | HUD chipek, social gombok, finom háttér |
| `--surface-1` | `rgba(0,0,0,.55)` | alap panel, kártya, tile, lista elem |
| `--surface-2` | `rgba(0,0,0,.72)` | kiemelt panel, dropdown, input fókuszban |
| `--surface-3` | `rgba(10,10,10,.92)` | modál, tooltip, context menu |
| `--surface-veil` | `rgba(var(--accent-rgb),.10)` | stat cella világos világháttér előtt (garázs) |
| `--overlay-hover` | `rgba(var(--accent-rgb),.08)` | hover réteg bármely felületen |
| `--overlay-press` | `rgba(var(--accent-rgb),.16)` | lenyomott állapot |
| `--surface-active` | `var(--accent)` | kiválasztott elem (inverzió); alapból `#FFFFFF` |

### 2.4 Vonalak, scrimek, árnyékok

| Token | Érték | Használat |
|---|---|---|
| `--line-hairline` | `rgba(var(--accent-rgb),.10)` | tab sáv alatti track, elválasztó |
| `--line-soft` | `rgba(var(--accent-rgb),.24)` | checkbox keret, inaktív track |
| `--rule-muted` | `rgba(var(--accent-rgb),.28)` | függőleges rule alapállapotban |
| `--rule-active` | `var(--accent)` | függőleges rule aktív / kiválasztott blokkon; alapból `#FFFFFF` |
| `--rule-strong` | `var(--accent)` | erős rule állapotjelzéshez (hiba, pánik, prioritás, értesítéstípus) |
| `--scrim-menu` | `rgba(0,0,0,.45)` | teljes képernyős sötétítés menükben |
| `--scrim-edge` | `linear-gradient(to top, rgba(0,0,0,.7), transparent 40%)` | olvashatóság a szöveg alatti szélen |
| `--vignette` | `radial-gradient(ellipse at center, transparent 45%, rgba(0,0,0,.65) 100%)` | cinematic keret |
| `--vignette-panel` | `0 1.2rem 6rem .8rem rgba(0,0,0,.45)` | finom, helyi sötét átmenet a panel körül |
| `--shadow-text` | `0 .2rem 1.2rem rgba(0,0,0,.45)` | szöveg világos világháttér előtt |
| `--shadow-logo` | `0 .8rem 4rem rgba(0,0,0,.35)` | központi logó |
| `--shadow-panel` | `0 1.2rem 4rem rgba(0,0,0,.35)` | lebegő panel, modál |

**Szabály:** a mélységet elsősorban az átlátszóság különbsége adja, nem az árnyék. Árnyékot csak szövegre, logóra és lebegő panelre használj.

### 2.5 Játékos által választott UI akcentus (2026-09-23)

Szándékos, felhasználói kérésre bevezetett kivétel a korábbi „teljesen monokróm” szabály alól (2026-09-23; ugyanaznap kiterjesztve: az akcentus minden fehér részre vonatkozik, a chat szövegét kivéve): **Monochrome Cinematic + Player-Selected Accent.** A játékos a Játékospanel → Beállítások → **Megjelenés / UI akcentusszín** alatt előre beállított színt (Fehér `#FFFFFF`, Lila `#A855F7`, Kék `#3B82F6`, Cián `#06B6D4`, Zöld `#22C55E`, Sárga `#EAB308`, Narancs `#F97316`, Piros `#EF4444`, Rózsaszín `#EC4899`) vagy **bármilyen egyéni `#RRGGBB`** színt választhat. **A fehér az alapértelmezés.** Tárolás: `sf_settings` `interface.accent` (fiókhoz kötött); részletek: [docs/ui.md](docs/ui.md), [docs/settings.md](docs/settings.md).

| Token | Alap | Jelentés |
|---|---|---|
| `--accent` | `#FFFFFF` | a festett akcentus: a tárolt szín, vagy nagyon sötét színnél annak olvasható, világosított változata |
| `--accent-raw` | `#FFFFFF` | a tárolt érték változatlanul (előnézet, kijelzés) |
| `--accent-rgb` | `255,255,255` | `rgba(var(--accent-rgb), a)` áttetsző változatokhoz |
| `--accent-contrast` | `#000000` | szöveg / ikon akcentus kitöltésen: fekete vagy fehér, kontraszt alapján |
| `--accent-text` | `#FFFFFF` | szöveg, ikon, logó színe: legalább 4.5:1 a sötét felületen |
| `--accent-text-rgb` | `255,255,255` | a szövegtokenek (`--text-*`) alapja |
| `--accent-contrast-rgb` | `0,0,0` | halványított szöveg akcentus kitöltésen (`rgba(var(--accent-contrast-rgb), .62)`) |
| `--accent-muted` | `rgba(accent, .24)` | ritka, halvány akcentus-felület |
| `--accent-subtle` | `rgba(accent, .10)` | aktív navigációs sor finom háttere |

**Mi kapja az akcentust (tulajdonosi döntés, 2026-09-23 – minden fehér rész):** minden szöveg (elsődleges, másodlagos, harmadlagos, letiltott, ghost), címek, UI-ikonok (Boxicons), a dept-logó (CSS-maszk, `--accent-text` kitöltés) és a HUD PNG/SVG-grafikái (GPS-nyíl, sebességmérő-skála), vonalak, hairline-ok, rule-ok (`--rule-muted`, `--rule-active`, `--rule-strong`), hover/press rétegek, görgetősáv, fókusz-outline, kiválasztás, aktív kitöltések, folyamat- és stat-kitöltések, értesítés- és állapotjelzések, a teljes gameplay HUD (státuszgyűrűk, ikonok, sebességmérő, fokozat, szerverinfó, navigáció), okmánykártya, és a target minden világbeli köre (DUI-textúra `DrawSprite`-színezése, az állapotok opacitása megmarad). A `--mono-0` maga is az akcentus. Ahol a dokumentum „fehér”-t ír UI-elemre, az mostantól az akcentust jelenti (alapból fehér).

**Mi nem változik:** a sötét felületek (`--surface-*`, `--mono-600…1000`, scrimek, vignette, árnyékok), a fekete; a **chat szövege** (szerző, üzenet, rendszersor, beviteli szöveg, javaslatok – a `.chat` gyökéren fehérre visszaállított szövegtokenek; a chat vonalai, görgetősávja és kijelölése követi az akcentust); tárgy- és portréképek (grafika, nem fehér UI-elem); a színválasztó saját színtere; a loading screen (fiók előtt fut, mindig fehér); a **`sf_phone`** teljesen. Nincs globális hue-filter.

**Kontraszt:** két olvasható változat. `--accent` (kitöltés, vonal): ha a szín a sötét panelfelületen (`--mono-800`) 3:1 alatt van, csak HSL-világossága emelkedik 3:1-ig. `--accent-text` (szöveg, ikon, logó): ugyanígy 4.5:1-ig (WCAG szöveg). Az akcentus-kitöltésen a szöveg (`--accent-contrast`) az APCA alapján fekete vagy fehér (lila, kék, piros, rózsaszín → fehér; sárga, cián, zöld, narancs, fehér → fekete), WCAG 3:1 őrrel; fix fekete szöveg akcentus-kitöltésen tilos. A tárolt preferencia sosem változik és nem cserélődik presetre.

**`sf_phone` külön vizuális rendszer** (iPhone / iOS saját design, Light/Dark mód, app-ikonok): az akcentus nem jut el hozzá és nem színezi. Külön, tudatos telefonos akcentus később vezethető be.

**Új SF NUI:** töltse be a közös `sf.css`-t / `tokens.css`-t, a manifestben szerepeljen a `@sf_ui/client/presentation.lua`, és a React oldal a közös `mount`-tal induljon – az akcentust így automatikusan megkapja. Kiemeléshez `var(--accent)` / `var(--accent-contrast)` / `var(--rule-active)` / `var(--surface-active)` tokent használjon; saját hex-, `#fff`- vagy `--mono-0`-kitöltés kiválasztásra tilos.

---

## 3. Tipográfia

### 3.1 Betűcsalád

```css
--font: "Montserrat", "Segoe UI", sans-serif;
```

- Helyi `woff2` fájlok a resource-ban (`files {}` az fxmanifestben), ne Google Fonts CDN-ről.
- Súlyok: **300** (light pár), **500** (body), **600** (label), **700** (gomb, lista), **800** (címek, display).
- `font-variant-numeric: tabular-nums;` minden számnál (pénz, sebesség, idő, rendszám).
- Magyar ékezetes nagybetűk (Ő, Ű) ellenőrzése minden új képernyőn.

### 3.2 Skála (1rem = 10px @ 1080p, lásd 4.1)

| Token | px@1080 | Súly | Tracking | Sormagasság | Használat |
|---|---|---|---|---|---|
| `--fs-hero` | 96 | 800 | -0.01em | 0.9 | `POLICE #001`, loading headline |
| `--fs-display` | 64 | 800 | -0.005em | 0.95 | jármű- vagy karakternév (showcase) |
| `--fs-title` | 40 | 800 / 300 | 0 | 1 | képernyőcím (`INTERFACE OPTIONS`) |
| `--fs-h2` | 28 | 800 | 0 | 1.05 | hero lista elem, detail fejléc |
| `--fs-overline` | 20 | 600 | 0.2em | 1 | gyártó / keresztnév a display fölött |
| `--fs-section` | 18 | 600 | 0.02em | 1.1 | szekciócím (`CHANGE INTERFACE`) |
| `--fs-h4` | 16 | 700 | 0.02em | 1.2 | lista elem cím, kártyanév, játékosnév |
| `--fs-body` | 14 | 500 | 0 | 1.45 | leírás, instrukció, tipp |
| `--fs-label` | 12 | 600 | 0.06em | 1.2 | gomb, tab, meta label |
| `--fs-micro` | 10 | 600 | 0.08em | 1.2 | stat label (`ENGINE`), mértékegység |

### 3.3 Szedési szabályok

- **NAGYBETŰ:** címek, gombok, tabok, label-ek, lista címek.
- **Mondatkezdő kisbetű:** szükséges hiba- és állapotüzenetek. Alapvető kezelési instrukciót nem írunk a panelekre.
- Soronként max. ~60 karakter leírásnál.
- Magyar szövegek hosszabbak: ne adj fix szélességet label-eknek, használj `width: max-content` vagy flex-et.

### 3.4 Súlypárosítási minták

| Minta | Felépítés | Példa |
|---|---|---|
| **Split title** | 300 + 800, azonos méret | `ÖVERFLÖD` **`ENTITY XXR`**, `INTERFACE` light `OPTIONS` |
| **Ghost suffix** | 800 + 300 `--text-ghost` (vagy körvonalas) | **`DEVELOPER`**`MODE` |
| **Label / value** | label 500 `--text-secondary` + érték 700 primary | `PRICE` **`$6,500,000`**, `SLOTS` **`19`** |
| **Overline + display** | overline 600 széles trackinggel + display 800 | `ÖVERFLÖD` / `[LOGO]ENTITY XXR` |
| **Breadcrumb** | 500 + `\|` vagy `//` + 800 | `STORE` \| **`PREMIUM MOTORSPORT`** |
| **Kontextus + hero** | kis sor (title méret, split) + hero | `IMPOUND // MARK SMITH` / **`POLICE #001`** |

---

## 4. Térköz, rács, skálázás

### 4.1 Felbontásfüggetlen skálázás

A teljes UI rem-ben méretezett, a gyökér a képernyő **magasságához** kötött. 1080p-n 1rem = 10px, 1440p-n 13.33px. Ultrawide monitoron sem nyúlik szét, mert a magasság a referencia.

```css
html { font-size: calc(100vh / 108); }
```

A dokumentumban minden méret 1080p-s pixelben is szerepel a könnyebb tervezéshez.

### 4.2 Térköz skála (4px alap)

| Token | rem | px@1080 |
|---|---|---|
| `--space-1` | .4 | 4 |
| `--space-2` | .8 | 8 |
| `--space-3` | 1.2 | 12 |
| `--space-4` | 1.6 | 16 |
| `--space-5` | 2.4 | 24 |
| `--space-6` | 3.2 | 32 |
| `--space-7` | 4.8 | 48 |
| `--space-8` | 6.4 | 64 |
| `--space-9` | 9.6 | 96 |

### 4.3 Safe area és zónák

```css
--safe-x: 5vw;
--safe-y: 6.5vh;
```

```
┌──────────────────────────────────────────────────────────────┐
│  TL: identitás, breadcrumb,             TR: pénz, státusz,   │
│      képernyőcím                            social, stat     │
│                                                              │
│                    C: SZABAD ZÓNA                            │
│              (jármű / karakter / logó)                       │
│                                                              │
│  BL: hero név, minimap,     BC: navigáció,   BR: speedo,     │
│      info blokk                 carousel,        fő akció    │
│                                 szabad terület               │
└──────────────────────────────────────────────────────────────┘
```

- A bal oldali zónák balra, a jobb oldaliak jobbra zártak. Középre zárt csak a C és BC zóna.
- Jobb oldali listák, blokkok: `text-align: right` és a függőleges rule a jobb szélen (vagy a tartalomhoz tapadó bal oldali bar, lásd 6.7).

### 4.4 Komponens méretek

| Token | rem | px@1080 | Használat |
|---|---|---|---|
| `--tile-l` | 9.6 | 96 | fő tab tile (beállítások) |
| `--tile-m` | 7.2 | 72 | pause menu gombok |
| `--tile-s` | 4.8 | 48 | kis toggle tile, social gomb |
| `--tile-xs` | 3.2 | 32 | ikon a chipben, bezáró gomb kicsiben |
| `--card` | 19.2 | 192 | carousel kártya (négyzet) |
| `--chip-h` | 3.2 | 32 | pénz / info chip magasság |
| `--stat-h` | 5.8 | 58 | stat cella (ENGINE, FUEL, PLATE) |
| `--btn-h` | 4.4 | 44 | szöveges gomb |
| `--input-h` | 4.8 | 48 | input mező |
| `--row-h` | 5.6 | 56 | beállítás sor (label + toggle) |
| `--rule-w` | .3 | 3 | függőleges rule |
| `--gap-tile` | .8 | 8 | tile-ok közti rés |
| `--gap-card` | 2 | 20 | carousel kártyák közti rés |

---

## 5. Forma, felület, mélység

- **Radius:** `0`. Nincs lekerekítés gombon, inputon, kártyán, chipen.
- **Keret:** paneleken nincs border. Az elválasztást a felület-opacitás és a rés adja.
- **Rés, nem vonal:** tile-ok és chipek között `--gap-tile`, egymás melletti panelek között `--space-5`.
- **Függőleges rule:** a tartalmi blokkok (szekció, info, player identity, kártya) csoportosítója. 3px, alapból `--rule-muted`, aktív blokkon `--rule-active`.
- **Rétegek sorrendje (alulról):** játékvilág → vignette / scrim → letterbox → panelek → tartalom → toast / modál.

Minden önálló saját panel és dialog kap `--vignette-panel` box-shadow-t: lágy, fekete átmenetet közvetlenül a panel körül. Az átmenet követi a panel méretét és mozgatását, nem takarja a tartalmat, és nem fog el egérinputot. A karakterválasztón a különálló lista, létrehozás és adat/üres állapot körül jelenik meg; a karakter-előnézet közepe szabad marad. A kompakt target csak a saját listája körül kapja, teljes képernyős sötétítés nélkül. A karakterválasztó kiválasztás nélküli állapotában kizárólag „Nincs kiválasztva” szerepel, ikon és magyarázó bekezdés nélkül.

---

## 6. Motívumok (signature elemek)

Ezek adják a rendszer felismerhetőségét. Használd őket következetesen, de ne halmozd: képernyőnként max. 2–3 különböző motívum.

### 6.1 Saját márkalogó

A hero szöveg vagy a képernyőcím előtt a workspace `dept-logo.svg` fájlja jelenik meg, az eredeti arányokkal, monokróm fehér változatban. A közös `BrandLogo` komponens helyi példánya: `sf_ui/web/images/dept-logo.svg`. A logót nem rajzoljuk újra, nem nyújtjuk, nem adunk hozzá színes hátteret vagy glow-t. Mérete a cím betűméretéhez igazodik (1em), `object-fit: contain` mellett.

Használat: képernyőcím, display név (jármű, karakter). Máshol nem.

### Target: közvetlen műveletek

A target felülete oktatósúgó nélkül működik: nincs állapotot magyarázó címke vagy kattintás/kurzor/Esc felirat. Aktív célzáskor a közeli, elérhető interakciós pontokon fehér kör jelenik meg; a középső céljelet a körre irányítva látszanak a tényleges műveletek. A hatótávon kívüli, de közeli (alap 8 m) világbeli pontokat kisebb, halvány kör jelöli: megtalálható, de még nem célozható és nem ad műveletet. Üres helyre kattintás nem fogja meg a kamerát; a Saját karakter nézet külön művelet marad. A Vissza, a hiba és a folyamatban lévő kérés szükséges visszajelzésként megmarad. Banknál „Bank megnyitása”, ATM-nél „ATM használata” a művelet neve.

**Két külön renderer (2026-09-18):**

| Réteg | Renderer | Megjelenés |
|---|---|---|
| Világbeli kör | **DUI**: egyetlen közös DUI-példány egy átlátszó, 64 px-es SVG-kört rajzol egy runtime textúrába; minden pont ugyanazt a textúrát kapja `DrawSprite`-tal | fehér stroke, átlátszó közép, glow és színes állapot nélkül |
| Céljel + műveletlista | NUI (React) | a 7. fejezet komponensei |

- **Méret 1080p-n:** használható (aktív) kör **18px** átmérő, felfedező kör **12px**. A méret a képernyőmagassággal skálázódik (720p alatt legalább 0,8×), 4K-n így 36px, fizikailag azonos.
- **Mindig kör:** a sprite szélessége és magassága külön, a saját tengely felbontásával normalizálódik, ezért 16:9, 16:10, 21:9 és 32:9 képarányon sem ellipszis.
- **Célzási terület = látható kör:** a használható kör célzási sugara az átmérő fele (1080p-n 9px), ugyanazzal a magasságskálával.
- **Állapotok opacitással, nem színnel:** megcélzott kör teljes fehér (alpha 255), használható 190, felfedező 110. A NUI nem rajzol kört és nem kap pontpozíciót.
- **Hold mód (alap), ox_target-szerűen:** a Left Alt felengedése azonnal és teljesen bezár mindent – célzást, műveletlistát, almenüt, NUI-fókuszt, keep-inputot, kurzort –, akkor is, ha a lista már kurzort kapott. A már elküldött műveletet nem vonja vissza. Toggle módban a második lenyomás zár.

### Automatikus adatfrissítés

- Adatfrissítő **Frissítés gomb nincs** a saját SF felületeken.
- A nyitott, adatot lekérdező nézet alapból **15 másodpercenként** frissül a közös `useAutoRefresh` segítségével. Az eseményalapú frissítés továbbra is azonnali; a target, karakterlista és inventory-slotok meglévő push/preview folyamata megmarad.
- Bezárt vagy elrejtett UI nem pollol. Nem indul új lekérés, amíg az előző tart; bezáráskor az időzítő megszűnik, a késői válaszokat a munkamenet-ellenőrzés eldobja.
- Írás, nyitott megerősítő ablak, aktív mezőszerkesztés és nem mentett Group Creator-piszkozat alatt a periodikus frissítés vár. Nem dobhat fel elvetési kérdést, nem írhatja felül a bevitt mezőt, és nem válthat fület, szűrőt vagy oldalt.
- Háttérfrissítés alatt a meglévő adatok láthatók maradnak; nincs teljes tartalmi villanás vagy új loading-képernyő. Hiba után a következő időzített lekérés újrapróbálkozik.
- Az appearance kamera/modell-előnézete és a helyi szerkesztőpiszkozat nem töltődik újra időzítve; csak a ruhaszettlista. Az inventoryban nincs kulcs- vagy pénztárcanézet; a kontextusművelet (kesztyűtartó, csomagtartó, átadás) csak nyitott inventorynál, 350ms-onként frissül, a tárgymozgatás szerver-push szerinti marad. A valódi műveletek (például admin megjelenés-újratöltés) és a célzott hibajavító Újrapróbálás nem adatfrissítő gombok.

### 6.2 Dupla perjel elválasztó `//`

Két fogalom összekapcsolása egy sorban: `GARAGE // AUTOPIA PKWY`, `OWNED BY // JOBS`, `IMPOUND // MARK SMITH`. 300-as súly, `--text-tertiary`, `0.3em` margó mindkét oldalon.

### 6.3 Függőleges rule

3px vonal a blokk szélén. Balra zárt blokknál bal oldalt, jobbra zártnál jobb oldalt. Aktív blokkon fehér, egyébként `--rule-muted`.

### 6.4 Sarokkonzolok (corner brackets)

L alakú, 3px vastag vonalak a kiválasztott hero kártya jobb felső és bal alsó sarkán, `1.2rem`-rel kifelé tolva. Csak a fókuszban lévő, carouselben kiválasztott elemen (dealership, multicharacter slot).

### 6.5 Ghost szó

A cím második fele szinte láthatatlan (`--text-ghost`, 300) vagy körvonalas (`-webkit-text-stroke: 1px rgba(255,255,255,.18); color: transparent;`). Admin és rendszerképernyőkön jelzi a módot: `DEVELOPER MODE`, `ADMIN PANEL`.

### 6.6 Diagonális shardok

Nagy, elforgatott paralelogrammák a háttérben: fehér 6–14% és fekete 40–60% opacitással, kb. **-37°** szögben, bal felülről jobb alulra. Nagyon lassan sodródnak (20–40 mp ciklus).

Használat: **csak** loading screen és multicharacter háttér.

### 6.7 Tartalomhoz tapadó bar lista

Jobbra zárt hero lista (impound, multicharacter slotok). Minden elem szélessége a tartalmához igazodik (`width: max-content`), a bal oldali 1rem széles bar ezért a szöveg hosszától függően „lépcsőzik”. A kiválasztott elem bar-ja fehér és teljes magasságú, a többi `--rule-muted`.

### 6.8 Billentyűzet súgó nélkül

A billentyűzetes működés megmarad; látható billentyűsapka és magyarázó súgósor nincs. Lásd 7.9.

### 6.9 Halványított vezető nullák

Fix szélességű számoknál a vezető nullák `--text-disabled` színűek: `0`**`42`** MPH, `00000`**`0`** MI. Így a szám mindig ugyanakkora helyet foglal, de a tényleges érték olvasható.

---

## 7. Komponensek

Minden komponens állapotai: **default, hover, focus, active/selected, disabled**. A monokróm állapotjelölés részletei: 11. fejezet.

### 7.1 Tile (ikon gomb)

| Tulajdonság | Érték |
|---|---|
| Méret | `--tile-l` / `--tile-m` / `--tile-s` / `--tile-xs` |
| Háttér | `--surface-1` |
| Ikon | `--text-primary`, a tile 25%-a |
| Hover | + `--overlay-hover` |
| Active | fehér háttér, fekete ikon |
| Label | csak az aktív tile alatt, `--fs-label`, `--space-3` távolságra |
| Disabled | opacity .3 |

Tile sor: `gap: var(--gap-tile)`, alatta opcionálisan `--line-hairline` teljes szélességű track.

### 7.2 Szöveges gomb

| Variáns | Háttér | Szöveg | Mikor |
|---|---|---|---|
| **Primary** | `#FFF` | `#000` | fő akció (Vásárlás, Játék, Kivétel) |
| **Secondary** | `--surface-1` | primary | másodlagos akció (Próbavezetés, Mégse) |
| **Ghost** | átlátszó | `--text-secondary`, hover primary | harmadlagos (Teleport, Szerkesztés) |

Magasság `--btn-h`, padding `0 2.4rem`, `--fs-label` 700. Képernyőnként egy primary gomb.

### 7.3 Hold-to-confirm (veszélyes művelet)

Törlés, karakter törlés, disconnect. Piros helyett: secondary gomb, amelyen nyomva tartáskor egy fehér kitöltés halad balról jobbra **1200ms** alatt, a szöveg a kitöltés alatt fekete (két réteg, `clip-path`-szal). Felengedéskor 200ms alatt visszafut. Label: `TARTSD LENYOMVA A TÖRLÉSHEZ`.

### 7.4 Tabok

**Underline tab** (admin, dashboard):
- Szöveg `--fs-h2` 800, inaktív `--text-tertiary`, hover `--text-secondary`, aktív primary.
- Alatta teljes szélességű `--line-hairline` track, az aktív tab alatt `.4rem` fehér vonal, amely a tabok között csúszik (`transform`, `--dur-base`).

**Tile tab** (beállítások): tile sor (7.1), az aktív tile inverz, label alatta.

### 7.5 Lista elem (admin lista)

```
┌────────────────────────────────────────────┐
│  [ikon]   AUTOPIA PKWY                   × │
│           SLOTS 19                         │
└────────────────────────────────────────────┘
```

- Háttér `--surface-1`, magasság ~9.6rem, ikon 4.8rem.
- Cím `--fs-h4` 800, meta sor: label `--text-tertiary` + érték primary, `--fs-label`.
- Törlés `×`: jobb felső sarok, `--text-tertiary`, hoverre primary.
- **Selected:** fehér háttér, fekete szöveg és ikon, a meta label `rgba(0,0,0,.45)`.
- Elemek között `.4rem` rés. Görgetősáv: `.3rem` széles, fehér thumb, `--line-hairline` track.

### 7.6 Hero lista (jobbra zárt)

Impound, multicharacter slotok, garázs járműlista nagy nézetben.

- Elem: `width: max-content`, jobbra zárt, bal oldalon 1rem-es bar (6.7).
- Cím `--fs-h2` 800, alatta `PLATE` **`BHF 244`** (label/value), alatta állapot `--fs-label` 800 (`ELÉRHETŐ`, `LEFOGLALVA`).
- Kiválasztott: bar fehér, háttér `--surface-1`. A többi: háttér nincs vagy `--surface-0`, bar `--rule-muted`.
- Nem elérhető elem: teljes elem `--text-disabled`, állapot szöveggel jelölve.

### 7.7 Stat cella

```
┌──────────────────┐
│ ENGINE           │
│ ████████████████ │
└──────────────────┘
```

- Magasság `--stat-h`, min. szélesség 15.6rem, háttér `--surface-1` (világos világ előtt `--surface-veil`).
- Label `--fs-micro`, `--text-tertiary`.
- Érték: vagy `.6rem` magas fehér bar `rgba(255,255,255,.15)` tracken, vagy `--fs-h4` 800 szöveg (`ERF 543`).
- Mellette navigációs tile (`>`), számláló tile (`27`) és függőleges pozíciójelző (`.6rem` széles, a kitöltés a lista pozíciója).

### 7.8 Info chip (pénz, azonosító, job)

```
[■][ $893 500 120 ]   [$][ $0 ]
```

- Két rész, `--chip-h` magasság: **ikon blokk** (négyzet, fehér háttér, fekete ikon) + **érték blokk** (`--surface-1`, `--fs-label` 700, padding `0 1.6rem`).
- HUD-ban halványabb változat: mindkét blokk `--surface-0`, az ikon fehér, az érték után áll.
- Chipek között `--gap-tile`.

### 7.9 Bezárás és billentyűzet

- A bezárógomb × ikon, akadálymentes „Bezárás” névvel, látható ESC- vagy Bezárás-felirat nélkül.
- ESC, Tab, Enter és a nyílbillentyűk meglévő kezelése tovább működik. Nincs külön láblécsúgó vagy billentyűsapka.
- A billentyűhöz kötött panel ugyanazzal a billentyűvel bezárható. A játékos aktuális FiveM-kiosztását követi, nem a gyári billentyűt. Gépelés és billentyűismétlés nem csukja be a panelt; a funkcióbillentyű szövegmezőből is használható. A target saját hold/toggle módját követi.
- A `KeyHint` export és a régi CSS csak kompatibilitásból marad; a saját panelek nem használják.

A pedmenu és a megjelenésszerkesztő ruhaváltozatai a teljes elérhető listában folyamatosan `0…N−1` sorszámot kapnak, DLC-gyűjteményenkénti újrakezdés nélkül. Az „Alapértelmezett” / „Nincs” külön választás. A lista végén a léptetés megáll. A megjelenített sorszám csak címke: mentéskor az eredeti collection/drawable/texture azonosítók maradnak érvényben.

### 7.10 Beállítás sor (toggle)

```
┌──────────────────────────────┐ ┌──────┐
│          USE SHADOWS         │ │  ×   │
└──────────────────────────────┘ └──────┘
```

- Label cella: `--surface-1`, középre zárt `--fs-label` 700, magasság `--row-h`.
- Állapot cella: `--row-h` négyzet, `--gap-tile` réssel.
  - **Ki:** `--surface-1`, `×` ikon `--text-tertiary`.
  - **Be:** fehér háttér, fekete `✓` ikon.
- Letiltott sor: az egész sor opacity .3.
- Váltáskor az állapot cella 160ms alatt invertál.

### 7.11 Checkbox (kompakt)

Admin felületen, a label mellett jobbra: 1.6rem négyzet. Ki: `--line-soft` 2px keret. Be: teljes fehér kitöltés. Letiltott: `.8rem`-es `--text-disabled` négyzet.

### 7.12 Szegmentált választó

`JOB | PLAYER`: egymás mellett tapadó cellák, aktív fehér/fekete, inaktív `--surface-1` + `--text-secondary`. Magasság 3.2rem, `--fs-label` 700.

### 7.13 Cinematic Select (dropdown)

Minden saját SF panel egyetlen közös választója: `Select` az `sf_ui/react/select.jsx`-ben (exportálva az `sf_ui/react/index.jsx`-ből). A CEF natív `<select>` popupja nem használható: platformfüggő és kilóg a rendszerből. A régi, 8rem magas „dobozos” változat megszűnt.

```
FIZETÉSI MÓD                     ← mezőcímke a vezérlő fölött (7.15 label)
┃ BANK                        ⌄  ← zárt: 4.8rem, 3px rule balra, --surface-1
┌──────────────────────────────┐ ← .4rem rés, a triggerhez horgonyozva
│ KÉSZPÉNZ                     │ ← sor 4.4rem, hover --overlay-hover
│██BANK████████████████████████│ ← kiválasztott: fehér háttér, fekete szöveg
│ KÁRTYA                       │
└──────────────────────────────┘   --surface-3, legfeljebb 8 sor, görgethető
```

**Zárt vezérlő (trigger)**

| Tulajdonság | Érték |
|---|---|
| Magasság | `--input-h` (4.8rem), a közös input/sor skála része |
| Háttér | `--surface-1`; hover + `--overlay-hover` |
| Csoportosító | bal oldali `--rule-w` (3px) rule: alapból `--rule-muted`, hoverre `--text-secondary`, nyitva / billentyűfókuszban `--rule-active` + `--surface-2` |
| Érték | `--fs-label` 700, `.06em`, NAGYBETŰ, egy sor, túlcsordulásnál ellipszis |
| Placeholder | `—`, `--text-tertiary` |
| Chevron | külön, csendes jobb oldali ikon (`--text-tertiary`); nyitva felfelé mutató ikon és `--text-primary`, **forgatás nélkül** |
| Keret, radius, glow | nincs; billentyűfókusznál `.2rem` fehér outline (11. fejezet) |
| Letiltott | opacity .3, nem nyílik |

A mezőcímke a vezérlő fölött áll (`Field`), nem ugyanabban a sorban.

**Nyitott lista (listbox)**

- Portálban, `position: fixed`, közvetlenül a trigger alatt `.4rem` réssel; szélessége legalább a triggeré, tartalomhoz nőhet, legfeljebb 48rem.
- `--surface-3` + `--shadow-panel`, nincs dekoratív keret és radius.
- Sor: `--btn-h` (4.4rem) minimum, padding `0 --space-4`, `--fs-label` 700 NAGYBETŰ, `--text-secondary`. A hosszú magyar szöveg több sorba törik, nem vágódik le.
- Hover / billentyűs aktív sor: `--overlay-hover` + `--text-primary`. Kiválasztott: inverzió (fehér / fekete). Letiltott sor: opacity .3, kihagyja a navigáció.
- Legfeljebb 8 sor magas, utána görget (`.3rem` fehér thumb); az aktív sor mindig láthatóvá görgetődik.

**Elhelyezés:** lefelé nyílik, ha alatta elfér vagy ott több a hely; különben felfelé (flip). Mindig a safe area-n belül (vízszintesen `5vw`, függőlegesen `6.5vh`), a maximális magasság a szabad oldalhoz igazodik. Ablakméret-változáskor és görgetéskor újrapozicionál.

**Mozgás:** nyitás `--dur-fast` (160ms) `--ease-out`: opacity + `.8rem` irányított eltolás (lefelé nyíló lista felülről, felfelé nyíló alulról) + rövid `clip-path` reveal. Zárás azonnali. Reduced motion: csak 120ms fade, eltolás nélkül.

**Billentyűzet és fókusz:** Tab a triggerre; ArrowDown / ArrowUp / Enter / Space nyit. Nyitva: nyilak, Home / End, PageUp / PageDown, gépelés (típus szerinti ugrás, magyar kisbetűsítéssel); Enter / Space választ és visszaadja a fókuszt a triggernek; Tab bezár és továbblép. **ESC először csak a listát zárja**, a mögötte lévő panelt nem; zárt listánál az ESC a panelé. Kattintás a listán kívül bezár. Látható billentyűsúgó nincs.

**Akadálymentesség:** trigger `role="combobox"`, `aria-haspopup="listbox"`, `aria-expanded`, `aria-controls`, `aria-activedescendant`; lista `role="listbox"`; sorok `role="option"` + `aria-selected` / `aria-disabled`.

**API:** `options` = `[[value, label, disabled?]]` vagy `[{ value, label, disabled }]`; `onChange(value, option)`. `name` esetén rejtett input viszi az értéket a `FormData`-ba, és a változás buborékoló `input` eseményt küld (űrlap dirty-követés); `defaultValue` nem vezérelt módot ad. Nyitott lista alatt az automatikus frissítés vár.

Érintett saját felületek: admin menü, banking, dashboard (enum beállítás), dealership (márkaszűrő), Group Creator, megjelenés/pedmenu, valamint minden közös megerősítő dialógus mezője. A régi vanilla `sf_ui/web/management.js` csak kompatibilitási asset, saját panel nem használja.

### 7.14 Slider

- Track `.4rem`, `rgba(255,255,255,.12)`. Kitöltés fehér.
- Thumb: `.4rem × 2.4rem` függőleges fehér bar (nem kör).
- Végpont label-ek a track fölött: `--fs-micro`, `--text-tertiary` (`MINŐSÉG` / `TELJESÍTMÉNY`).

### 7.15 Input

- Háttér `--surface-1`, magasság `--input-h`, padding `0 1.6rem`, szöveg `--fs-body` 600.
- Placeholder `--text-tertiary`. Label az input fölött: `--fs-micro`, `--text-tertiary`.
- Fókusz: `--surface-2` + `.2rem` fehér alsó vonal. Nincs glow.
- Hiba: az alsó vonal fehér és szaggatott, alatta `⚠` ikon + hibaszöveg `--fs-label` primary.

### 7.16 Szekciócím

`--fs-section` 600, `--text-tertiary`, nagybetű, alatta `--space-4`. Opcionálisan jobbra egy ghost akció (`ÚJ LÉTREHOZÁSA`).

### 7.17 Info panel és értesítés

**Info (garázs, interakció):**
```
[×]  [ Információ ]
     [ JÁRMŰ KIVÉTELE ]
```
- Bezáró tile (`--tile-m` magasság), mellette cím chip (`--surface-1`, `--fs-h4` 500), alatta bullet sorok (`.8rem` fehér négyzet + `--fs-body`).

**Toast / notify (megvalósítva: `sf_notifications`, [docs/notifications.md](docs/notifications.md)):**
- Háttér `--surface-2`, függőleges rule balra (3px = `--rule-w`). Nulla radius, nincs glow és nincs `backdrop-filter`.
- Ikon `1.8rem` + cím `--fs-label` 800 NAGYBETŰ (`.04em`) + leírás `--fs-body` 500 `--text-secondary`
  + opcionális metadata-sor `--fs-micro` 600 `--text-tertiary` NAGYBETŰ. Ismétlődésnél jobbra `×5` számláló.
- Alul `.2rem` fehér időzítő vonal, amely a lejárat alatt zsugorodik.
- **Pozíció:** saját horgony a gameplay frame jobb szélén (`right: 1.5vw; top: 30vh`), `34rem` széles,
  `max-width: 30vw`; a stack **lefelé** nő `--gap-tile` réssel, így érkezéskor semmi nem mozdul el.
  A TR zóna a HUD-é (szerverinfó, pénz, job), a TC a navigációé, a BL/BR a műszereké, a TL a chaté –
  ezért került a notify a jobb oldal közepére. A horgony konfigurálható (`x`: bal/közép/jobb, `y`, `gutter`, `width`).
- Belépés jobbról `1.6rem` + fade (`--dur-base`, `--ease-out`); kilépés rövidebb fade (`--dur-fast`) + magasság-összecsukás.
- **Típus ≠ szín.** `info` / `success` / `warning` / `error` / `system` csak ikonnal (`bx-info-circle`,
  `bx-check-circle`, `bx-error`, `bx-x-circle`, `bx-shield-quarter`), rule-erősséggel és felület-opacitással tér el.
- **Prioritás** a típustól független: `normal` alap; `important` `--surface-3` + fehér rule;
  `critical` ugyanez + sarokkonzol (6.4) és azonnali hely a stackben.
- Egyszerre legfeljebb 3 kártya, a többi korlátos sorban vár. Reduced motion: nincs eltolás, 120 ms,
  az időzítő vonal megmarad (információ).
- **Passzív réteg:** `pointer-events: none`, soha nincs NUI-fókusz, kurzor vagy HUD-rejtés.
- 1280×720, 1920×1080, 2560×1440, 3440×1440 és 3840×2160 felbontáson tesztelve (`docs/notifications-review/`).

### 7.18 Carousel kártya

- Négyzet `--card`, háttér `--surface-1`, logó középen (6.4rem, fehér monokróm), név alul `--fs-h4` 700.
- Kiválasztott: fehér háttér, fekete logó és név, sarokkonzolok (6.4).
- Fölötte bal oldalt számláló: **`287`** `/ 290` (`--fs-h2` 800 + `--fs-micro` `--text-tertiary`), jobbra szűrő ghost gomb ikonnal.
- A carousel a BC zónában, a vége felé halványodik (`mask-image: linear-gradient(to right, #000 85%, transparent)`).

### 7.19 Status ring (HUD)

- Kör 5.6rem, háttér `--surface-0`, középen ikon 1.8rem.
- Ív: `.5rem` fehér stroke, track `rgba(255,255,255,.14)`, SVG `stroke-dashoffset` animálva 240ms.
- Alacsony érték (küszöb alatt): kritikus állapot (11. fejezet), a kör invertál és pulzál.
- Sorrend és ikonok fixek: élet, páncél, étel, ital, (stressz, oxigén opcionálisan).

### 7.20 Sebességmérő

- 270°-os ív, `.8rem` fehér stroke `rgba(255,255,255,.14)` tracken, a bal alsó sarokból indul.
- Sebesség `--fs-hero` 800, 3 számjegy, halvány vezető nullák (6.9).
- Alatta mértékegység (`KM/H`) `--fs-micro` `--text-tertiary`, kilométeróra `--fs-label` tabular, halvány nullákkal.
- Fokozat doboz: 4.8rem négyzet, **fehér háttér, fekete szám** (`--fs-h2` 800). Üres: `N`, hátramenet: `R`. Az `sf_transmission` váltójával (2026-09-26) a doboz / sáv a választót mutatja: **`N`** vagy **`D`** (D-n belüli hátramenetben is `D`), a sávban a másik állás halványan mellette; új elem nincs ([docs/hud.md](docs/hud.md) „Váltó”).

### 7.21 Minimap keret

```
┌────┬──────────────────────────────┐
│ ÉK │ MARATHON AVE          08:03  │
│    │ Prosperity St                │
├────┴──────────────────────────────┤
│           [ natív radar ]         │
└───────────────────────────────────┘
```

- Fejléc: iránycella (`--surface-2`, `--fs-label` 800), utca `--fs-h4` 700 + keresztutca `--fs-micro` `--text-secondary`, idő jobbra `--fs-h4` 700 tabular.
- A radar natív: a keret pozícióját 1080p-s referenciapixelben számold, a radart `SetMinimapComponentPosition`-nel igazítsd hozzá.
- A keret mellett függőleges ikonoszlop (öv, motor, lámpa, tempomat) `--surface-1` háttéren. Inaktív ikon `--text-disabled`, aktív primary.

### 7.22 Függőleges mérő (üzemanyag)

`.8rem` széles, 28rem magas, `rgba(255,255,255,.12)` track, alulról fehér kitöltés, alul ikon `--fs-label`. Alacsony szintnél kritikus állapot.

#### 7.22.1 Nitro-mérő (`sf_nitro`, 2026-09-26)

A függőleges mérő HUD-változata a járműműszerek mellett: `.8em` széles, `8em` magas sáv `--line-soft` tracken, alulról
`--text-primary` kitöltés, fölötte `NITRO` (`.8em` 800, tág betűköz), alatta az érték egész százalékban (`1.5em` 800,
tabular). A műszerek sötét számlapján áll (a hőfokmérőtől balra), csak beszerelt palacknál. **Futó lövés = akcentus-
inverzió:** a felirat `--accent` háttéren `--accent-contrast`, a kitöltés `--accent`. Alacsony (≤ 15 %) pulzál
(csökkentett mozgásnál nem), üres halvány. Külön layout-blokk, saját mérettel ([docs/hud.md](docs/hud.md) „Nitro-mérő”).

### 7.23 Játékos identitás blokk

```
┃ MARK SMITH [1]
┃ EMS // Jr. EMT
┃ KÉSZPÉNZ  $0
┃ BANK      $21 516 185
```

Függőleges rule balra, név `--fs-h4` 800, azonosító 500, munka `--fs-body` 500, label/value sorok (`--fs-micro` tertiary + `--fs-label` 600 primary). TL zóna.

### 7.24 Social gombok

`--tile-s`, háttér `--surface-0`, ikon `--text-secondary`, hoverre primary + `--overlay-hover`. Sorban `--gap-tile` réssel.

---

## 8. Képernyő-sablonok

### 8.1 Loading screen

```
┌──────────────────────────────────────────────────────────────┐
│ [▶][◎][◆]                               Csatlakozva mint zsx │
│   ╲╲╲ fehér shard                                ╲╲╲ fekete  │
│                                                              │
│                         [ LOGÓ ]                             │
│                                                              │
│              ERŐFORRÁSOK BETÖLTÉSE   64%                     │
│                                                              │
│ ┃ Tipp: a garázsban az [F] gombbal szűrhetsz.                │
│ ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━░░░░░░░░░░░░░░░░░░░░░░░░░░░░ │
└──────────────────────────────────────────────────────────────┘
```

- Háttér: előre elmosott és desaturált kép vagy videó (nincs mögötte játék, ezért a blur és a szürkítés az asseten legyen, ne futás közbeni `filter`).
- Shardok (6.6), vignette, középen logó, lassú „lélegző” opacity (0.85 ↔ 1, 4s).
- Folyamatjelző: `.2rem` fehér vonal a safe area alján, fölötte fázis label és százalék.
- Tippek: BL zóna, rule-lal, 8 mp-enként cross-fade.
- A betöltés végén: automatikus továbblépés, 600ms fade to black.

**Megvalósítás (`sf_loading`, 2026-09-19):**
- Sima HTML/CSS/JS (a loadscreen alatt az `sf_ui` még nem feltétlenül fut). A tokenek a `tokens.css` pontos másolatai (tesztelve), a Montserrat és a logó helyi fájl. Nincs CDN.
- A százalék és a fázis **csak valós FiveM eseményből** jön (`loadProgress`, `startInitFunctionOrder`, `startDataFileEntries`, `endInitFunction`), monoton. Kitalált progress vagy fázis nincs. A százalék háromjegyű, tabular, halványított vezető nullákkal (6.9).
- Háttér: opcionális `assets/background.webp` / `.mp4`, előre feldolgozva; nélküle sötét monokróm radial háttér. Shardok -37°-ban, 24–40 s-os lassú drifttel.
- A logón nincs `drop-shadow` (átlátszó háttérnél a CEF halvány négyzetet rajzolhat köré).
- Vége: az `sf_spawn` `sf:loadingDone` üzenetet küld (600ms fade), majd shutdown; watchdog 10 s (ha nincs `sf_spawn`) / 180 s. Reduced motion: nincs drift és lélegzés, 120ms fade. Részletek: `docs/loading-screen.md`.

### 8.2 HUD

```
┌──────────────────────────────────────────────────────────────┐
│                                   [#00001][EMS // JR. EMT ■] │
│                                     [$21 516 185 ■][$0 ■]    │
│                                                              │
│                                                              │
│                                                        ╭───╮ │
│ ┌ÉK┬MARATHON AVE  08:03┐ ▯ ┃  ◉                        │042│ │
│ │  └Prosperity St      │ ▯ ┃  ◉                        KM/H  │
│ │     [ radar ]        │ ▯ ┃  ◉                        [ 2 ] │
│ └──────────────────────┘ ▯ ┃  ◉                              │
└──────────────────────────────────────────────────────────────┘
```

- Minden HUD elem `--surface-0` vagy háttér nélküli + `--shadow-text`.
- Járművön kívül a sebességmérő, üzemanyag és jármű ikonoszlop elrejtve (fade 320ms).
- A HUD nem használ vignette-et vagy letterboxot.
- Menü megnyitásakor a HUD 160ms alatt eltűnik.

**Megvalósított `sf_hud` kiterjesztés (2026-09-15):** a meglévő Monochrome Cinematic rendszer, közös tokenek, helyi Montserrat/Boxicons és eredeti dept-logó maradnak. A három státusz- és három sebességmérő-stílus megmarad. Az alsó gameplay műszerek célzott safe-area kivételek. **Alapállapotban** a státuszblokk balra, minden sebességmérő jobbra kerül, `1.5vw` oldaltávolsággal és `2vh` alsó távolsággal, a **kirajzolt** szélhez mérve (első cella, látható háttér, tárcsa); a konténerpadding és az SVG viewBox üres sávja nem számít bele. Látható minimap esetén az alapállapotú státuszblokk alja `19vh`; a natív minimap komponenspozíciói változatlanok. A játékos a `/hud` → ELRENDEZÉS SZERKESZTÉSE módban két csoportot mozgathat (állapot, jármű). Ez viewport-arányos, verziózott (v2) layoutként mentődik, és radarváltáskor nem ugrik. A régi, verzió nélküli pixelpozíció legacy adat, soha nem kerül alkalmazásra. Részletek: [docs/hud.md](docs/hud.md). A felső HUD-blokkok ugyanezt a gameplay keretet használják: a szerverinformáció (logó, azonosító, idő) jobb felül `1.5vw`/`2vh`, a navigáció felül középen `2vh`; mindkettő mozgatható.

Minden státusz ugyanabból a ringgyárból és geometriából épül, csak az ikon, az érték és az állapot tér el. Az alacsony érték a cellán belüli inverzió + lépcsős pulzálás, outline vagy méretváltozás nélkül. Körstílusban `5.6rem` kör, dobozstílusban `4.4rem × 5.2rem` cella, mindkettőben `2rem` négyzetes ikonhely. A sávstílus `26rem` széles, két egyenlő oszloppal; az előnézet ugyanezt a szélességet tartja. A minimap alapból gyalog rejtett, járműben megjelenik; az állandó térkép kapcsoló továbbra is felülírhatja a gyalogos alapállapotot.

**Rádiós HUD (2026-09-24, egységes `sf_radio`):** opcionális, mozgatható és méretezhető (80–140%) blokk a bal
zónában (`44vh`), egy elem két nézettel: normál módban `RÁDIÓ // frekvencia` és a frekvencián lévők neve rang
nélkül; frakció módban `szervezet // csatorna` 3px bal rule-lal, a tagok ranggal (rendvédelmi csatornán a
szolgálatban lévő állomány, a máshol lévők csatornájával). Az adó sora akcentus-inverzió + mikrofon ikon,
legfeljebb 6 sor + `+N`. Módváltáskor minden sor kicserélődik; a beállítás, a méret és a pozíció közös. Csak
tokenek, `em`-alapú skálázás; `/hud` → RÁDIÓ fül. A kézi készülék LCD-je fizikai kijelző (nem akcentus-színezett,
tulajdonosi döntés); a jobb szélső fizikai gomb a módváltó, a kijelző jobb felső sarkában `NRM` / inverz `FAC`.
[docs/hud.md](docs/hud.md) „Rádiós HUD”, [docs/radio.md](docs/radio.md).

**Járműműszerek (2026-09-25, `sf_mechanic`):** a sebességmérő, a turbónyomás-mérő és a hőfokmérő három külön
mozgatható és méretezhető blokk (70–150 %). A két kis óra kerek, 240°-os skálájú, vékony (5) ívű: a kitöltés
`--text-primary`, a sín `--line-soft`, osztás `--text-tertiary`; középen az érték (kisebb, 1,9em) + mértékegység; a
számlap a sebességmérő saját sötétje (`rgba(20,20,24,.75)`). Turbó: −10 PSI vákuumtól a végkitérésig, erősebb
0-vonal, nincs cím, `LAUNCH` csak rajtprogramnál, a végkitérés száma az ív vége mögött. Hőfok: 50–130 °C, a meleg
zóna a sínen jelölve; meleg = inverz érték, kritikus = lépcsős villogás. Alaphely: turbó a sebességmérő fölött,
hőfok tőle balra. [docs/hud.md](docs/hud.md) „Járműműszerek”.

A `/hud` külön beállításnézet: bal oldali Karakter/Jármű vezérlők, jobb oldali élő műszerelőnézet, súlykontrasztos cím, inverz kiválasztás és 3px csoportosító vonalak. A settings scrimje vignette-et kap, miközben a gameplay HUD eltűnik; játék közben nincs teljes képernyős vignette. Automatikus helyi mentés és csak az aktuális fület érintő visszaállítás; ×, ESC és konfigurált nyitó billentyűvel bezárás, látható billentyűsúgó nélkül. Ez felületi kiterjesztés, nem új globális token vagy vizuális világ. [Implementáció és ellenőrzés](docs/hud.md).

### 8.3 Pause menu

```
┌──────────────────────────────────────────────────────────────┐
│ ┃ MARK SMITH [1]                                  [▶][◎][◆]  │
│ ┃ EMS // Jr. EMT                                             │
│ ┃ KÉSZPÉNZ $0  BANK $21 516 185                              │
│                                                              │
│   (karakter a bal harmadban)      [ LOGÓ ]                   │
│                                                              │
│                              [UI] [⚙] [▦]                    │
│                            UI BEÁLLÍTÁSOK         [KILÉPÉS]  │
└──────────────────────────────────────────────────────────────┘
```

- Kliens: `TriggerScreenblurFadeIn`, NUI: `--scrim-menu` + vignette.
- Navigáció: `--tile-m` sor BC zónában, aktív inverz, label alatta.
- Kilépés: secondary gomb BR zónában, hold-to-confirm.

### 8.4 Beállítások panel

```
┌──────────────────────────────────────────────────────────────┐
│ [LOGO]INTERFACE options                                         │
│ [◆][♥][▣][✉][○][?][⚙][✥]                                     │
│     HUD                                                      │
│ ──────────────────────────────────────────                   │
│ FELÜLET VÁLTÁSA        BEÁLLÍTÁSOK                           │
│ [ KÖR            ⌄ ]   [      3D HASZNÁLATA      ][×]        │
│                        [ ALACSONY ÉRTÉK JELZÉS   ][✓]    ◉   │
│                        [      ÁRNYÉKOK           ][×]  (élő  │
│ KOMPONENSEK            FRISSÍTÉSI IDŐKÖZ          előnézet)  │
│ [♥][▣][●][▼]           MINŐSÉG ━━╋─────── TELJESÍTMÉNY       │
└──────────────────────────────────────────────────────────────┘
```

- Bal 50%: vezérlők két oszlopban. Jobb 50%: élő előnézet a játékvilág fölött (a jármű vagy karakter elmosva).
- A panel mögött nincs doboz: a vezérlők közvetlenül a scrim-en ülnek.

### 8.5 Admin / dashboard

```
┌──────────────────────────────────────────────────────────────┐
│ [LOGO]DEVELOPERmode                                             │
│ GARÁZSAK   LEFOGLALÓK   JÁRMŰVEK                             │
│ ━━━━━━━━───────────────────────                              │
│ LISTA          ÚJ LÉTREHOZÁSA                                │
│ [■ AUTOPIA PKWY  ×]  ┃ [■] GARAGE // AUTOPIA PKWY ✎  TULAJ // MUNKÁK
│ [▪ DEL PERRO #1  ×]  ┃ SLOTS 19                              │
│ [▪ EASTBOURNE    ×]  ┃ ÁLLAPOT AKTÍV                         │
│ [▪ ELGIN AVE     ×]  ┃ BEÁLLÍTÁSOK            + JÁRMŰVEK ┃   │
│ [▪ ...           ×]  ┃ LETILTÁS        ▪      VAPID CRUISER┃ │
│                      ┃ PRIVÁT          ■      + MUNKÁK    ┃   │
│                      ┃ AKCIÓK [TELEPORT]      RENDŐRSÉG   ┃   │
└──────────────────────────────────────────────────────────────┘
```

- 3 oszlop: lista (~25%), részletek (bal rule-os szekciók), kapcsolatok (jobbra zárt, jobb rule-os szekciók).
- A detail fejléc `--fs-h2`, `//` elválasztóval, szerkesztés ikon mellette `--text-tertiary`.
- Hozzáadás: `+` ikon a szekciócím előtt, ghost stílusban.

### 8.6 Showcase (garázs, dealership, ruhabolt)

```
┌──────────────────────────────────────────────────────────────┐
│ ▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀ letterbox ▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀ │
│ [×][Információ]              [MOTOR][ÜZEMA.][RENDSZ.][>][27]▐│
│    [ JÁRMŰ KIVÉTELE ]                                       │
│                                                              │
│                  ( jármű, sekély DOF )                       │
│                                                              │
│ Ö V E R F L Ö D                                              │
│ [LOGO]ENTITY XXR                 [🚗]                           │
│                           JÁRMŰLISTA                         │
│ ▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄ │
└──────────────────────────────────────────────────────────────┘
```

**Dealership változat:** TL breadcrumb, TC márkalogó + split title + `ÁR` **`$6 500 000`**, TR pénz chipek, bal oldalt vékony ikon rail (`--surface-1`, 7.7rem széles, teljes magasság), BC carousel, BR `PRÓBAVEZETÉS` secondary gomb.

- **Dealership kamera (SF-szabály, 2026-09-18 módosítva):** a bemutató jármű mindig a configban megadott ponton és irányban áll (`showroom.preview`, `vec4`), és a configban megadott nézetből látszik (`showroom.camera`: kamera pozíció, célpont, FOV). A kamerát az `sf_spawn` adja kölcsön (`AcquireShowcaseCamera`), 600ms-os átúszással és sekély DOF-fal; bezáráskor, próbavezetéskor, DOWNED-nál visszaúszik a gameplay kamerára. A játékos nem mozdul, nem fordul; a panel idejére saját, véletlenszerű privát dimenzióba kerül (más játékos nem látja őt és a bemutató járművét). **Nyilak:** ←/→ körbeforgatja a kamerát a jármű körül (a magassági szög marad), ↑ közelít, ↓ távolít a `minDistance`–`maxDistance` határok között; nyomva tartva folyamatos. Szövegmezőben, nyitott lenyíló listában és a vásárlási ablakban a nyilak nem a kamerát mozgatják. Látható billentyűsúgó nincs (0. szabály 12.). Scripted kamera továbbra is csak az `sf_spawn/client/selector/*`-ban jön létre.
- **Garázs (2026-09-19):** ugyanez – az előnézeti másolat a garázs `preview.coords` pontján és irányában áll, a `preview.camera` nézetből látszik (`sf_spawn` lease), a nyilak ugyanúgy körbeforgatnak és zoomolnak. A lista ↑/↓ léptetése megszűnt (kattintás, Tab).
- **Próbavezetés overlay:** a teljes panel bezár, NUI-fókusz nincs. Egyetlen kis, nem fókuszálható chip **alul középen** a safe area alján (a bal felső sarok a chaté, 8.10; a HUD jobb felül és középen van): `PRÓBAVEZETÉS // ZENTORNO` (`--fs-label` 700, a név 800) + hátralévő idő `01:42` (`--fs-h4` 800, tabular). `--chip-h` magas, `--surface-1`, bal oldali 3px fehér rule, `pointer-events: none`, belépés alulról. Nincs gomb, carousel, stat, billentyűsapka vagy magyarázat. A játék HUD-ja közben látható marad.
- **Garázs előnézet:** a kiválasztott saját jármű lokális, csak megjelenítési másolata (modell, rendszám, mentett megjelenés) a garázs mellett; a játékos helyben marad, csak privát routing bucketbe kerül. Nincs külön vezérlő: a lista kiválasztása váltja.
- Járműváltáskor: a név clip-reveal-lel cserélődik (a régi felfelé ki, az új alulról be), a stat bar-ok 600ms alatt töltődnek.
- **Fizikai garázs panel (SF Garages 2.0, 2026-09-24):** a belsővel rendelkező garázsnak nincs előnézete és nincs kamera-lease (a járművek bent állnak). A jobb oszlop tetején szegmentált szakaszválasztó (`JÁRMŰVEK` / `INGATLAN` / `HOZZÁFÉRÉS` / `FELSZERELÉS`, csak a jogosult szakaszok); a szakasz tartalma a jobb oszlopban, balról jobbra olvasható `--surface-0` blokkokban (tények: micro overline + érték, sorok: `--surface-1`), a bal oldali hero a szakasz neve és a garázs tényei (belső, parkolóhelyek, állapot, „A garázsban vagy”). Szabad garázsnál csak az `INGATLAN` szakasz látszik (ajánlat). Pénzmozgás (vásárlás, bérlés, befizetés) és leszerelés a közös megerősítő dialógussal; legördülők a közös `Select`, jelölők `sf-checkbox`; billentyűsúgó nincs, a középső harmad szabad.

### 8.7 Multicharacter

```
┌──────────────────────────────────────────────────────────────┐
│ ▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀ │
│ [LOGÓ kicsi]                        ▐ MARK SMITH            │
│                                     ▐ EMS // BANK $21 516 185│
│   ( karakter a bal-közép                   ▐ JANE DOE        │
│     harmadban, DOF )                       ▐ RENDŐRSÉG       │
│                                        ▐ + ÚJ KARAKTER       │
│ M A R K                                                      │
│ [LOGO]SMITH                               [TÖRLÉS]  [ JÁTÉK ]   │
│ [ JÁTÉK ]   [ TÖRLÉS ]                                     │
│ ▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄ │
└──────────────────────────────────────────────────────────────┘
```

- Háttér: desaturált világ + shardok halványan (6.6) + letterbox.
- Slotok: hero lista (7.6). Az üres slot `--text-tertiary` + `+` ikon, bar `--rule-muted`.
- BL: keresztnév overline-ként, vezetéknév display-ként saját logóval.
- BR: `JÁTÉK` primary, `TÖRLÉS` hold-to-confirm secondary.
- Karakterváltás: fade to black 320ms → kamera és ped csere → fade in 480ms, közben a név clip-reveal.
- Karakterkészítő űrlap: két oszlop, input (7.15), szegmentált választók (nem, stb.), dátumválasztó három inputból (ÉÉÉÉ / HH / NN).

### 8.8 Kiválasztó lista (impound, lefoglaló)

- TL: kontextus sor (`LEFOGLALÓ // MARK SMITH járművei`, split) + hero (`RENDŐRSÉG #001`).
- TR–jobb szél: hero lista (7.6).
- C: a kiválasztott jármű.
- BL: akció kártya rule-lal: `JÁRMŰ KIVÉTELE` `--fs-h4` 800 + `A kivétel díja **250 $**` `--fs-body`, kivétel gombbal.

### 8.9 Kisebb elemek (ox_lib jellegű)

- **Text UI:** BL zóna, művelet neve egy `--surface-1` sávban, rule balra; alapvető kezelési magyarázat nélkül.
- **Progress bar:** BC zóna, 32rem széles, `.4rem` fehér kitöltés, fölötte label `--fs-label` 700 és százalék jobbra.
- **Context menu / menü:** TR vagy jobb közép, `--surface-2`, elemek lista elem (7.5) kompakt változatban (`--row-h`), fejléc split title-lel.
- **Dialog / alert:** középen, max. 48rem, `--surface-3` + `--shadow-panel`, cím `--fs-h2`, akciók jobbra lent (primary + ghost).

### 8.10 Chat / command autocomplete

```
┌──────────────────────────────────────────────────────────────┐
│ Blade Tyreek: sziasztok                    (HUD: TR, TC)     │
│ ┃ Szerver újraindítás 5 perc múlva.                          │
│ Duke Harrelson: jövök                                        │
│ ┃/c▌                                ← input, 3px aktív rule  │
│ /CAR    [MODEL]  Jármű lehívása     ← kijelölt: inverz       │
│ /CARD                                                        │
│ /CARRY  [ID]     Játékos cipelése                            │
│                                                              │
└──────────────────────────────────────────────────────────────┘
```

MTA:SA-szerű, **nem** Discord-szerű: nincs avatar, buborék, időbélyeg vagy csatorna-fül.
Megvalósítás: `sf_chat`, lásd `docs/chat.md`.

- **Pozíció:** saját horgony a gameplay frame bal felső sarkában (`left: 1.5vw; top: 2vh`, mint a HUD blokkjai), `width: 50rem; max-width: 40vw`, így sosem éri el a középvonalat. A HUD a TR és TC zónát használja, a TL a chaté. Ezért került a próbavezetés chip alulra (8.6).
- **Passzív stack (zárva):** nincs panel és nincs háttér. Az utolsó 8 sor `--fs-body` 500, a szerző 700 és `:` után áll. Az olvashatóságot csak a text-shadow adja. 10 s után a sor 1200ms (`--dur-cinematic`) alatt teljesen elhalványul; új sor teljes fénnyel érkezik.
- **Sortípusok:** játékos (`NÉV: szöveg`), rendszer (szerző nélkül: `--text-secondary`, bal `.2rem` `--rule-muted` rule, `--space-2` behúzás), print (konzol: `--fs-label` 600, `--text-tertiary`). Színkód nincs, a FiveM `^n` kódok eltűnnek.
- **Nyitva:** az egész előzmény (max. 150 sor) `--surface-0` alapon, `max-height: 36rem`, vékony görgetősáv, `--space-2`/`--space-3` padding. Új sor csak akkor görget, ha alul állt.
- **Input:** közvetlenül a lista alatt (`--space-2` rés), 3.8rem magas, `--surface-2`, bal 3px `--rule-active` rule, `--fs-body` 600. Placeholder: `Írj üzenetet…` (`--text-tertiary`). Nincs gomb és nincs billentyűsúgó.
- **Javaslat popup:** közvetlenül az input alatt, `--surface-3`, 3.4rem-es sorok, legfeljebb 7 látható (utána görget). Oszlopok: parancsnév `--fs-label` 700 NAGYBETŰ (`/CAR`), paraméterek `--fs-label` 600 NAGYBETŰ `--text-tertiary` (`[MODEL]`), help `--fs-label` 500 `--text-secondary`, egy sorban, ellipsisszel. Hover: `--overlay-hover`.
- **Kijelölt sor:** inverz (fehér alap, fekete szöveg, a paraméter és a help `rgba(0,0,0,.62)`), bal 3px rule.
- **Argumentum-hint:** pontos parancs + szóköz után a lista helyére egy sor kerül: parancs, paraméterek, az aktuális paraméter `--text-primary`, mellette a help. Bal rule `--rule-muted`.
- **Billentyűzet:** `T` nyit, `/` parancs módban nyit, `Enter` küld (félig beírt parancsnévnél előbb kiegészít), `Esc` zár, `Tab` kiegészít, `↑`/`↓` a listában léptet, lista nélkül a saját előzményben. A billentyűk FiveM key mappingek (átállíthatók); a felületen nem jelennek meg (0. szabály).
- **Rejtés:** passzív állapotban rejtett HUD-rejtésnél, pause menüben, screen fade alatt és karakterválasztón; nyitva mindig látszik. Másik NUI-fókusz mellett nem nyitható.
- **Reszponzív:** 1rem = magasság / 108, ezért 720p-n kisebb, 4K-n nagyobb, az arány azonos. A szélesség ultrawide-on is a 40vw-os korlát alatt marad. 1280×720, 1920×1080, 2560×1440, 3440×1440 és 3840×2160 felbontáson tesztelve (`docs/chat-review/`).
- **Reduced motion:** a fade megmarad (információ), de 120ms.
- **Biztonság:** a szöveg mindig React szövegcsomópont, HTML-ként soha nem renderelődik.

### 8.11 Okmány (személyazonosító)

```
┌──────────────────────────────────────────────────────────────┐
│ ▌OKMÁNYOK                                            [×]     │
│  Személyazonosító igazolvány                                 │
│ ┃ SAN ANDREAS ÁLLAMI NYILVÁNTARTÓ                            │
│ ┃ SZEMÉLYAZONOSÍTÓ IGAZOLVÁNY              [ ÉRVÉNYES ]      │
│ ┃ ┌────┐ NÉV                                                 │
│ ┃ │ BT │ Blade Tyreek                                        │
│ ┃ └────┘ SZÜLETÉSI IDŐ      NEM                              │
│ ┃        1990. 04. 02.      Férfi                            │
│ ┃ OKMÁNYSZÁM      KIÁLLÍTVA        LEJÁRAT                   │
│ ┃ SA AB-123456    2026. 09. 20.    —                         │
│ ┃ [ IGAZOLVÁNY PÓTLÁSA ]                                     │
│ ▌KORÁBBI OKMÁNYOK                                            │
│ ┃ SA AB-000001              PÓTOLVA      2026. 01. 02.       │
│                    ┌───────────────────────┐                 │
│                    │ FELMUTATOTT OKMÁNY    │ ← passzív, BC   │
│                    └───────────────────────┘                 │
└──────────────────────────────────────────────────────────────┘
```

Megvalósítás: `sf_identity`, lásd [docs/identity.md](docs/identity.md).

- **Kártya:** fizikai okmány **ID-1 arányban** (`aspect-ratio: 1.586`, 46rem a panelen, 40rem a
  passzív kártyákon), `--surface-3` felület generált monokróm guilloche-mintával (ismétlődő
  hajszálvonalak + radiális fény, képfájl nélkül), bal 3px `--rule-active` rule, `--shadow-panel`,
  nulla radius. Fejléc-sáv: hatóság `--fs-micro` 600 `.16em` NAGYBETŰ `--text-tertiary`, okmánynév
  `--fs-h4` 800 NAGYBETŰ, jobbra állapotchip; alatta `.1rem` `--line-hairline`.
- **Mezők:** bal oldalt fénykép (10.4 × 13rem), mellette `dt`/`dd` sorok fix `8.6rem` címkeoszlopban
  (`dt` `--fs-micro` 600 `.1em` NAGYBETŰ `--text-tertiary`, `dd` `--fs-body` 700). Lábban NEM /
  KIÁLLÍTVA / LEJÁRAT egymás mellett, jobbra az aláírás (dőlt, aláhúzott vonalon, ellipszissel),
  legalul apró betűs megjegyzés. Hiányzó lejárat: `—`. Csak létező adat kerül rá.
- **Érvénytelen okmány:** a chip inverz, a törzs `.62` opacitás, és a kártya arcára `--fs-h2` 800
  NAGYBETŰ **bélyegző** kerül (fehér keret, sötét alap), elforgatás nélkül.
- **Nyomtatott arc (`design.layout = 'artwork'`):** egy okmánytípus saját kártyaképet viselhet
  (`design.background`, a resource `web/images/` mappájából). Ilyenkor `data-ink="dark"` sötét
  tintára vált, és a felület **csak az értékeket** helyezi a grafika saját mezőibe – a címkéket a
  kép nyomtatja. A koordináták a grafika pixelrácsában vannak (46rem kártya = 460 px kép, tehát
  1 px = 0.1rem), így minden felbontáson fedik egymást. A kártya saját betűi (nyomtatott érték,
  kézírásos aláírás) **kizárólag erre a felületre** vonatkozó, tudatos kivételek a 3.1 alól; az
  interfész többi része Montserrat marad. Nem létező adat (magasság, haj, szem) helyén `—` áll.
- **Más domain nyomtatott sorai:** egy okmány olyan adatot is nyomtathat, amit nem az Identity
  birtokol – a jogosítvány kategóriáit az `sf_licenses` adja (`docs/licenses.md`). Ezek legfeljebb
  három rövid `CÍMKE  érték` sorként jelennek meg: nyomtatott arcon a grafika alsó szabad sávjában
  (`CLASS  A1, B, BE`, a kártya saját betűjével, az aláírás alatt és az `ISS` értéktől balra),
  saját arcon a mezőlista végén, ugyanazzal a `dt`/`dd` szedéssel. A kártya állapota a kettő
  **rosszabbika**: érvényes okmányon is `FELFÜGGESZTVE` / `ÉRVÉNYTELEN` bélyegző jelenik meg, ha a
  nyomtatott státusz nem érvényes. A felület ezeket az értékeket **soha nem találja ki**, és
  státuszkódnál/rövid szövegnél többet nem fogad el.
- A kártya mérete a panelen és a passzív kártyákon **azonos**: egy okmány, egy megjelenés.
- **Fénykép:** `--tile-l` × 1.25 méretű mező a kiállításkor készült fejképpel
  (`object-fit: cover`, `grayscale(1)`, hogy az okmány ne legyen az egyetlen színes elem).
  Fénykép hiányában ugyanez a mező a névkezdőbetűk monogramját mutatja `--surface-veil` alapon.
  A kép a FiveM saját pedheadshot-mechanizmusából jön (`nui-img`), nincs képrögzítő ciklus.
- **Állapot szín nélkül:** az érvényes chip `--line-soft` keret + `--text-secondary`; minden
  érvénytelen állapot (`LEJÁRT`, `VISSZAVONVA`, `PÓTOLVA`) **inverz** chipet kap (fehér alap, fekete
  szöveg), a kártya törzse és lába `.62` opacitásra halványodik, a bal rule `--rule-muted` lesz.
- **Panel:** `--scrim-menu` + `--vignette` fölött safe-area behúzás, a tartalom `84rem` széles
  oszlopban; titlebar, egynél több okmánytípusnál szegmentált típusváltó (7.12, a birtokolt
  típuson `bx-check`), kártya, `SectionRule` akciósáv (megjegyzések + gombok + `Alert`), végül a
  korábbi okmányok `--row-h` magas, bal rule-os sorai. Az igénylés/pótlás gomb csak az
  okmányirodában jelenik meg; azon kívül a helyére magyarázó megjegyzés kerül.
- **Elővett és felmutatott okmány:** ugyanaz a kártya kompakt változatban (`--surface-3`, kisebb
  monogram), a BC zónában (`bottom: 12vh`, `48rem`, `max-width: 40vw`), fölötte `SAJÁT OKMÁNY`,
  illetve `FELMUTATOTT OKMÁNY` overline, alatta `.2rem` fehér visszaszámláló vonal. A kettő egy
  oszlopban áll egymás alatt (`--space-4` rés). **Passzív réteg:** `pointer-events: none`, soha nincs
  NUI-fókusz és kurzor – idegen játékos nem veheti el a bemenetet. Magától tűnik el; a sajátot a
  konfigurált billentyű előbb elteheti, képernyőn megjelenő billentyűsúgó nélkül (0. szabály).
  Az irat elővétele (item használata) **sosem nyit fókuszált panelt**; a kezelőpanel a parancsé.
- **Reszponzív:** 1rem = magasság / 108; 800px alatti magasságon a mezőrács egy oszlopra,
  a láb két oszlopra vált. 1280×720, 1920×1080, 2560×1440, 3440×1440 és 3840×2160 felbontáson
  tesztelve (`docs/identity-review/`).
- **Reduced motion:** a belépés 120ms, eltolás nélkül; a visszaszámláló megmarad (információ).

---

### 8.12 Beleegyezés-kérdés (interakciók)

```
        ┌──────────────────────────────────────────┐
        │ ☍ CIPELÉS                                │
        │ Duke Harrelson a vállára szeretne venni. │
        │ 10 másodperced van válaszolni.           │
        │                [ ELUTASÍTÁS ] [ ELFOGADÁS ]│
        └──────────────────────────────────────────┘
```

Megvalósítás: `sf_interactions`, lásd [docs/interactions.md](docs/interactions.md).

- **A közös dialog, nem új komponens:** a kérdés az `sf_ui/react` `confirm()`-ja (`sf-dialog`),
  ugyanazzal a fejléc-sávval, `--fs-body` törzzsel, halvány `sf-dialog__note` sorral és jobbra
  zárt gombpárral, mint minden más megerősítés. Az `sf_interactions` NUI-oldala **csak ezt a
  dialogot hosztolja**; saját panelje nincs.
- **Passzív toast soha nem kérdez.** Az értesítés (7.17) egyirányú; egy döntést igénylő kérdés
  fókuszt kap, a kérdező neve **félkövér**, a művelet neve a fejlécben áll.
- **Nincs látható billentyűsúgó** (0. szabály): az ESC elutasításként zár, felirat nélkül.
- **Saját visszaszámláló nélkül:** a hátralévő idő egyetlen mondat a `note` sorban. A tényleges
  határidőt a szerver tartja; a felület csak leveszi a kérdést a képernyőről.
- A kérdés **nem cserélődik**: amíg egy kérdés a képernyőn van, egy másik nem veheti át a helyét.

### 8.13 Gyorssáv (inventory hotbar)

Megvalósítás: `sf_inventory` (állapot, használat) + `sf_inventory_ui` (megjelenítés), lásd
[docs/inventory.md](docs/inventory.md#12-gyorssáv-hotbar).

- **Panelen:** a táska rácsa alatt, `GYORSSÁV` címke (`--fs-label` 600, `--text-tertiary`, NAGYBETŰ),
  a táska-slotokkal azonos `.sf-slot` cellák. Kijelölt / célpont: inverzió. Üres hely: `--surface-0`.
- **Pozíciószám:** `--fs-micro` 600, `--text-tertiary`, a cella bal felső sarkában (inverz cellán
  `rgba(0,0,0,.45)`). Hely-sorszám, **nem billentyűsapka**: nincs keret, háttér vagy `kbd`, és nem
  állítja, melyik billentyű tartozik hozzá (az a játékos FiveM-kiosztása).
- **Játék közben:** passzív sor alul középen, a HUD alsó keretében (`bottom: 2vh`), `--tile-s` cellák,
  `--gap-tile` rés, `max-width: 40vw`. A lenyomott hely inverz. Belépés alulról `1.6rem` + fade
  (`--dur-base`), 2,4 s után rövidebb fade (`--dur-fast`), utána nincs a DOM-ban. `pointer-events: none`,
  soha nincs fókusz, kurzor vagy HUD-rejtés; nyitott panel, HUD-rejtő panel és pause menü alatt nem
  jelenik meg. A `--safe-y` alatt ér véget (a próbavezetés chip és az okmánykártyák helye szabad).
  Reduced motion: 120ms fade, eltolás nélkül.
- 1280×720, 1920×1080, 2560×1440, 3440×1440 és 3840×2160 felbontáson, 5 és 10 hellyel mérve
  (`tests/ui/check_inventory_hotbar.py`).

### 8.14 Bolt (`sf_shops`)

```
┌───────────────────────────────────────────────────────────────┐
│ [LOGO]24/7 SUPERMARKET                  [$][$500] [▣][$5 000] × │
│ BOLT // VEGYESBOLT                                              │
│ [ÖSSZES] ÉTEL  ITAL  EGÉSZSÉG            ┃ KOSÁR // 3 tétel      │
│ ┌──────┐ ┌──────┐ ┌──────┐               ┃ WATER  [−] 2 [+] $8 × │
│ │ kép/ │ │  B   │ │  W   │               ┃                        │
│ │ mono │ │BREAD │ │WATER │               ┃ VÉGÖSSZEG        $14   │
│ │ $6   │ │[KOSÁRBA]    │               ┃ [KÉSZPÉNZ][  BANK  ]   │
│ └──────┘ └──────┘ └──────┘               ┃ [      VÁSÁRLÁS      ] │
└───────────────────────────────────────────────────────────────┘
```

Megvalósítás: `sf_shops`, lásd [docs/shops.md](docs/shops.md). Középre zárt panel (`--surface-1`, `--vignette-panel`,
a háttér `--vignette`), max. `140rem × 82rem`, a tartalomhoz igazodó magasság (min. `60rem`), a safe area-n belül.
Egy hero: a bolt neve a titlebarban, alatta `BOLT // <típus>` breadcrumb. Egyenleg-chipek (7.8) csak a bolt fizetési
módjaira. Kategória-fülek: aktív = akcentus-inverzió. Termékkártya: `--surface-1`, kép (az inventory UI ikonja;
hiányában monogram), név `--fs-h4` 700 két sorban vágva, leírás két sorra fenntartott helyen, ár `--fs-h4` 800,
készlet/korlát `--fs-micro`; kosárban lévő kártya bal 3px `--rule-active`; elfogyott kártya `--text-disabled` +
„Elfogyott”. A kosár jobbra zárt blokk bal 3px `--rule-active` rule-lal; végösszeg `--fs-h2` 800; egy primary gomb
(Vásárlás). A megerősítés a közös `sf-dialog`, a szerveres quote soraival; függő állapotban minden tiltva. A belépő
animációk `backwards` kitöltésűek: a panel nem lehet a fix pozíciós dialóghátér tartalmazó blokkja. 1280×720,
1920×1080, 2560×1440, 3440×1440 felbontáson és lila/sárga akcentussal mérve (`tests/ui/check_shops.py`,
`docs/shops-review/`).

### 8.15 Műhely (`sf_crafting`)

```
┌───────────────────────────────────────────────────────────────────────┐
│ [LOGO]KÖZÖSSÉGI MŰHELY                                               × │
│ MŰHELY // MUNKAPAD                                                     │
│ [ÖSSZES] SZERSZÁM  EGÉSZSÉG       ┃ [kép]  EGÉSZSÉG                    │
│ ██[kép] BANDAGE████████████████   ┃        BANDAGE                     │
│ ██EGÉSZSÉG · ELKÉSZÍTHETŐ: 3███   ┃ SZÜKSÉGES ANYAGOK                  │
│   [RK] REPAIR KIT                 ┃ ⚠ CLOTH          7 / 20 [HIÁNYZIK 13]│
│        SZERSZÁM · ⚠ HIÁNYZÓ ANYAG ┃ GYÁRTÁSI IDŐ 1:00  EREDMÉNY 10× BANDAGE
│                                   ┃ MENNYISÉG [−][ 10 ][+]  [ GYÁRTÁS ] │
└───────────────────────────────────────────────────────────────────────┘
              ┃ GYÁRTÁS // BANDAGE 3×                  12 mp ┃  ← bezárt panel, futó munka (8.9)
              ┃ ━━━━━━━━━━━━━━░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░ ┃
```

Megvalósítás: `sf_crafting`, lásd [docs/crafting.md](docs/crafting.md). Középre zárt panel (`--surface-1`,
`--vignette-panel`, a háttér `--vignette`), max. `128rem × 78rem`, a safe area-n belül. Egy hero: a munkapad neve a
titlebarban, alatta `MŰHELY // <típus>` breadcrumb. Bal oldalt kategória-fülek (aktív = akcentus-inverzió) és a
receptsorok (`--surface-1`, kép vagy monogram, név `--fs-h4` 700, kategória és állapot `--fs-micro`; a kiválasztott
sor akcentus-inverzió). Jobbra a kiválasztott recept blokkja bal 3px `--rule-active` rule-lal: kép, név `--fs-h2`
800, leírás, szekciócím (7.16), anyagsorok `--btn-h` magasan. **A hiány nem csak szín:** ⚠ ikon (pulzál, reduced
motionnál nem), a sor bal `--rule-strong` rule-ja, félkövér „van” érték és inverz „HIÁNYZIK N” chip. Mennyiség: −/+
(`sf-icon-btn`) és beírható mező (7.15: fókuszban `--surface-2` + akcentus alsó vonal), a beírt érték a korlátok
közé szorul. Egy primary gomb (Gyártás). Futó munkánál a gomb helyén a munka blokkja (`--surface-2`, bal
`--rule-active`): állapot-label, név, `.4rem` akcentus-sáv (csak `transform`), százalék, hátralévő idő, eredmény,
secondary Leállítás; átvételre váró munkánál `--rule-strong` + ⚠ + primary Átvétel. Bezárt panelnél futó munka
mellett a 8.9 progress bar alul középen (`32rem`, `max-width: 40vw`, a safe area alján, `pointer-events: none`,
soha nincs fókusz). A belépő animációk `backwards` kitöltésűek. 1280×720, 1920×1080, 2560×1440, 3440×1440 felbontáson
és lila/sárga akcentussal mérve (`tests/ui/check_crafting.py`, `docs/crafting-review/`).

---

### 8.16 Szerviz (`sf_mechanic`)

> **2026-09-24: a szerviz a laptopon fut** (tulajdonosi döntés). A lenti panel-leírás a tartalomra (diagnosztika,
> kártyák, ECU, fékpad, munkalap) továbbra is érvényes, de a keret egy **laptop asztal**:
>
> ```
> ┌──────────────────────────── 1280 × 768 (90 rem) ─────────────────────────────┐
> │ [🔍]  ┌─ DIAGNOSZTIKA ────────────────────────────── – □ × ┐                    │
> │ DIAG  │ (a fül tartalma, görgetve)                          │                    │
> │ [🔧]  │   ┌─ MUNKA (fókusz: akcentus felső vonal) ── – □ ┐  │                    │
> │ KARB  │   │ lépés-minijáték, hátralévő idő, LEÁLLÍTÁS     │  │                    │
> │ …     └───┴────────────────────────────────────────────────┘                    │
> │ [💻] LA MESA AUTÓSZERVIZ  [DIAGNOSZTIKA][MUNKA]      SULTAN // SF2  17:40  [⏻]  │
> └──────────────────────────────────────────────────────────────────────────────┘
> ```
>
> - Az eszköz fix 1280 × 768 px, `html.mech-device-mode` alatt 1 rem = 768 / 90 px (tulajdonosi döntés 2026-09-25: az
>   olvashatóság miatt nagyobb, mint egy 1080p panel 108-a), így a NUI réteg és a prop DUI
>   képernyője pixelre azonosan rendez. Vetítve (`aligned`: `matrix3d` homográfia a kijelző négy sarkára, a belépés
>   csak átlátszóság – a transzformot soha nem animáljuk) vagy középre igazítva (`full`, `--vignette` alap).
> - Opak fekete képernyő (`--mono-1000` → `--mono-800` radiális), egy hero: a tálca bal oldalán a műhely neve (h1).
>   Ikonoszlop balra (ablakok soha nem takarják), ablakok `--mono-800` alapon, `4.4rem` címsor `--surface-2`-n,
>   a fókuszált ablak felső `.3rem` vonala akcentus, a többié `--rule-muted`; vezérlők: kis méret, teljes méret,
>   bezárás (a Munka ablak nem zárható). Tálca: futó alkalmazások (aktív = akcentus alsó vonal, a kis méretű
>   halványabb), jármű, óra, Lecsatlakozás (`bx-power-off`). Visszajelzés: toast a tálca fölött jobbra.
> - DUI (a laptop prop saját képernyője): készenléti kép (ikon, SF Szerviz, „Csatlakozásra vár”, óra) vagy az asztal
>   tükre (keretek, címek) – csak megjelenít.
> - Rajtprogram: nincs saját chip (2026-09-25): a nyomás a HUD turbónyomás-mérőjén épül, `LAUNCH` felirattal (8.2).
> - **Alkatrészek a járműnél (2026-09-25):** a laptop Alkatrészek alkalmazása csak lista. Amíg a karakternél alkatrész
>   van, jobb oldalt középen passzív lista (8.9-szerű: `--surface-1`, bal `--rule-w` akcentus vonal, nem fog kurzort):
>   `ALKATRÉSZEK NÁLAD` + rendszám, soronként név + hely, alatta állapot – ami illik: akcentus bal vonal, pipa,
>   „Csere: …”; ami nem: halvány, ok; alul egy mondat (pl. „Beszerelés: célozd meg a járművet.”, billentyű nélkül). A
>   targetről nyíló **beszerelő panel** nem a laptop: jobbra dokkolt képernyőpanel (`46rem`, max 40vw, `--surface-1`,
>   `--vignette-panel`, titlebar `--fs-h2` címmel „ALKATRÉSZCSERE”, alcím modell · rendszám), a sorok a `mech-row`
>   mintát követik; futó munkánál ugyanott a Munka blokk a lépés-minijátékkal.
> - Mérve: `tests/ui/check_mechanic.py` (vetítés, húzás, DUI, 4 felbontás, akcentus, monokróm).
> - **Alkatrész webáruház** (2026-09-24, `web/src/shop.jsx`): egy ablak három oszloppal – balra a kategóriák
>   (`mech-tab-btn`, aktív = akcentus kitöltés) és alul „A laptopnál” jármű; középen a Stage-kártyák szintenként
>   (`--surface-1`, felső `.3rem` `--rule-muted` vonal; a laptopnál álló járműhöz illő kártya vonala akcentus és
>   „Illik a laptopnál álló járműhöz” pipával; Stage 3-nál a motor a közös `Select`), a többi kategória sorlista
>   (név, súly, készlet-badge, ár, `+`); jobbra a kosár (sorok −/+ gombokkal, súly, összeg, csomagautomata `Select`,
>   bankkártyás fizetés egyenleggel, elsődleges „Megrendelés”). Megerősítés: táblázat a csomag tartalmával és az
>   automatával, akcentus bal vonal, „Vissza” + elsődleges „Fizetés: $…”; nyugta: rendelésszám + automata.
>   Csak-bolt módban (jármű nélküli laptop) ez az egyetlen, nem bezárható ablak. Ablakcím / feladat-címke
>   line-height 1.3: a nagybetűs ékezet (Á, É) nem vágódik le.


```
┌──────────────────────────────────────────────────────────────────────────────┐
│ [LOGO]LA MESA AUTÓSZERVIZ                                                   × │
│ SZERVIZ // SULTAN // SF2                                                      │
│ ██DIAGNOSZTIKA██ ┃ [MOTOR SF I4 2.0 TURBÓ] [FUTÁS 12 400 KM]  ┃ JÁRMŰ          │
│   KARBANTARTÁS   ┃ [SZEMREVÉTELEZÉS][HIBAKÓDOLVASÁS][🔒MOTOR] ┃ SULTAN         │
│   ALKATRÉSZEK    ┃ HIBAKÓDOK  ⚠ SFM-101 OLAJ                  ┃ ─ vagy ─        │
│   TELJESÍTMÉNY   ┃ MOTOR       DUGATTYÚK  92,0%  RENDBEN      ┃ MUNKA FOLYAMATBAN│
│   ECU · FÉKPAD   ┃ ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━░░░      ┃ OLAJCSERE 41%  │
│   MUNKALAP       ┃                                            ┃ [minijáték]    │
│   SZÁMLÁK        ┃                                            ┃ [LEÁLLÍTÁS]    │
└──────────────────────────────────────────────────────────────────────────────┘
              ┃ SZERVIZ // OLAJCSERE                     0:41 ┃  ← bezárt panel, futó munka (8.9)
```

Megvalósítás: `sf_mechanic`, lásd [docs/mechanic.md](docs/mechanic.md). Középre zárt panel (`--surface-1`,
`--vignette-panel`, háttér `--vignette`), max. `148rem × 84rem`, a safe area-n belül; a stage rácsa egy
`minmax(0,1fr)` sor, így egy hosszú fül (ECU-térképek) a középső oszlopban görget, a panel soha nem lóg ki. Egy hero:
a műhely neve a titlebarban, alatta `SZERVIZ // <modell> // <rendszám>`. Három oszlop: bal oldalt a fülek
(`18rem`, aktív = akcentus-inverzió; csak a hozzáférés szerinti fülek látszanak), középen a fül tartalma (görgetés,
akcentus-scrollbar), jobbra `38rem` oszlop bal 3px `--rule-active` rule-lal: üresjáratban a jármű (név `--fs-h2`
800), futó munkánál a munka blokkja (`--surface-2`: állapot-label, név, `.4rem` akcentus-sáv csak `transform`-mal,
százalék, hátralévő idő, a kiadott lépés minijátéka, secondary Leállítás; átvételre váró munkánál `--rule-strong`
+ ⚠ + primary Átvétel). Visszajelzés: `Alert` a jobb oszlop alján.

- **Diagnosztika:** mélység-chipek; a nem elérhető mélység letiltva, lakat ikonnal (nem csak halványítás).
  Hibakód-sor: ⚠ ikon (kritikusnál körös hibaikon) + kód `sf-num` + egység. Részegység-sorok: név 700, alcím
  `--fs-micro`, állapot-%, állapot-címke (HIBÁS / TÖNKREMENT: ⚠ + aláhúzás), `.3rem` állapotsáv; a vizsgálati
  mélység alatt „NEM LÁTHATÓ” címke.
- **Karbantartás:** műveletkártyák (ikon, név, idő // lépésszám, anyagsorok „van / kell”, szerszámsorok). **A hiány
  nem csak szín:** ⚠ ikon, bal `--rule-strong`, inverz „HIÁNYZIK N” / „HIÁNYZÓ SZERSZÁM” chip, a gomb letiltva.
- **Alkatrészek:** két oszlop – zsebben lévő alkatrészek (új / használt · állapot-%; nem illőnél tiltás-ikon + ok)
  és a beszerelt, kiszerelhető egységek.
- **Teljesítmény / ECU:** a „SF modellbecslés” felirat mindig látszik (info ikon). Menetjellemző-sávok (gyári = 1,00).
  ECU: paraméterek szegmentált kapcsolóval / beírható mezővel (7.15), a térkép-táblázat cellánként beírható, a cella
  háttere a tartományon belüli értékkel arányos szürke (monokróm); előnézet → a teljesítményblokk újra.
- **Fékpad / grafikonok:** két külön grafikon, mindegyiken **egy tengely** (nyomaték Nm, teljesítmény kW) – soha
  nem kettős tengely. Sorozatok: legutóbbi = folytonos 2px vonal, előző = szaggatott; jelmagyarázat + végcímke, így
  a megkülönböztetés nem szín; rámutatásra szálkereszt és tooltip; halvány rács; táblázatos nézet (`details`).
- **Munkalap / számla:** tételtáblázat `sf-num` számokkal, összesítő `dl`; új tétel a közös `Select`-tel; egy
  primary (Ajánlat küldése / Jóváhagyás és fizetés). Ügyfélnézet (`/munkalap`, `/szamlaim`): egyoszlopos törzs,
  ugyanazzal a titlebarral.
- **Minijátékok** (`web/src/steps.jsx`): a szerver nonce-ából determinisztikus elrendezés; gombok, nincs
  billentyű-tipp; a minimális időig „Várj a következő lépésig” állapot. Bezárt panelnél a 8.9 progress bar alul
  középen (`32rem`, `max-width: 40vw`, `pointer-events: none`).

1280×720, 1920×1080, 2560×1440, 3440×1440 felbontáson, lila és sárga akcentussal mérve
(`tests/ui/check_mechanic.py`, `docs/mechanic-review/`).

**Tuningszalon (2026-09-26, `web/src/tuner.jsx`, a 8.6 showcase mintája):** nincs középre zárt panel – a jármű a
középen él. Balra a menü (`min(48rem, 36vw)`, `--surface-1`, `--vignette-panel`, a safe area-n belül teljes
magasság): egy hero a titlebarban (a szalon neve, `--fs-h2`), alatta `TUNINGSZALON // <modell> // <rendszám>`;
csoport-fülek egy sorban (`--surface-2`, aktív = akcentus-inverzió, a címkék soha nem lógnak ki); az elemlista
`tuner-row` sorokkal (név 700 nagybetűs, alatta a jelenlegi / választott változat `--fs-micro`, jobbra ár és
chevron; a rendelésben lévő elem bal 3px `--rule-active`); egy elemen belül „Vissza” + elemnév, szakaszos elemnél a
közös `Select`, a változat-sorok: felszerelt = bal 3px rule + „FELSZERELVE” keretes címke (ár nélkül), választott
= akcentus-inverzió, festék / neon = 1,6rem-es színminta (adat, nem UI-szín). Jobbra alul a rendelés (`min(40rem,
30vw)`, bal 3px `--rule-active`): sorok (elem 700, változat `--fs-micro`, ár, × törlés), összeg `--fs-h2` 800,
kiszállítás `Select`, fizetési mód kétgombos választó (aktív = inverzió, alatta az egyenleg), egy primary
„Megrendelés”; megerősítés táblázattal, nyugta rendelésszámmal. Üres rendelés: halk jegyzet (`--fs-h4`), nem hero.
A bal és jobb szélen `--vignette`-szerű sötétítés, a középső harmad szabad. ESC: elem → lista → bezár. Billentyűsúgó
nincs (a nyilak a kölcsönzött kamerát forgatják). Mérve: `tests/ui/check_tuner.py` (4 felbontás, lila akcentus).
A beszerelő panel „Optikai elemek” szakasza a meglévő `mech-row` mintát követi; a „nem illik” indoka a név alatt
második sorban áll (hosszú mondat nem nyomja össze a nevet).

---

### 8.17 Adásvétel (`sf_vehiclesale`)

```
        ┌──────────────────────────────────────────┐
        │ ▤ ADÁSVÉTELI AJÁNLAT                      │
        │ Kovács Anna eladná neked: Sultan (AB12…)  │
        │ – vételár: $42 000                        │
        │ 30 másodperced van válaszolni. …          │
        │ FIZETÉS  [ BANKKÁRTYA · EGYENLEG … ▾ ]    │
        │                [ ELUTASÍTOM ] [ MEGVESZEM ]│
        └──────────────────────────────────────────┘
                 ▌ ELADÁS // VÁR: NAGY PÉTER   0:20
                 ▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔
```

Megvalósítás: `sf_vehiclesale`, lásd [docs/vehiclesale.md](docs/vehiclesale.md).

- **Nincs saját panel:** az eladó űrlapja (jármű a közös `Select`-ben, vételár mezővel és tartomány-súgóval) és a
  vevő kérdése (fizetési mód az egyenleggel) is a közös `confirm()` dialog, a 8.12 szabályaival (nem cserélődik,
  ESC = elutasítás, a határidő egy `note` mondat, a felület csak leveszi a kérdést).
- **Az eladó várakozó csíkja** a próbavezetés-chip mintája (8.6): alul középen, `--surface-1`, bal oldali 3px rule,
  `ELADÁS // VÁR: <NÉV>` + hátralévő idő (tabular), vékony, akcentusszínű fogyó sáv; `pointer-events: none`.
- A lap átlátszó és a pointert csak a dialog és a `Select` `body`-ba portált listája kapja.

### 8.18 Célpont-szerkesztő (`sf_target`, fejlesztői eszköz, 2026-09-27)

```
                                              ┌──────────────────────────────┐
                                              │ ◧ CÉLPONT szerkesztő // id  ×│
                                              │ [SZERKESZTÉS][   TESZT    ]  │
                                              │ [MOZG][FORG][MÉRET][HELYI][VILÁG]
          (szabad közép: világ, kör, gizmo)   │ [↶ VISSZAVONÁS][↷ ÚJRA]      │
                                              │ PISZKOZATOK  KÖZELI  POZÍCIÓ │
                                              │ ┃ POZÍCIÓ  X [..] Y [..] Z [..]
                                              │ ┃ ZÓNAMÉRET …   ELFORGATÁS    │
                                              │ ┃ INTERAKCIÓ  táv + élő értékek
                                              │ ┃ EXPORT [LUA][TÁBLA][VEC3]…  │
                                              │ ✓ MÁSOLVA                     │
                                              └──────────────────────────────┘
```

Megvalósítás: `sf_target/web/src/editor.jsx`, lásd [docs/target.md](docs/target.md#célpont-szerkesztő-sftargetedit).

- **Hely:** jobb szél a safe area-n belül (TR/BR zóna), `40rem` széles, `--surface-2` + `--vignette-panel`; a
  képernyő közepe mindig szabad (világ, célzó kör, gizmo). A tartalom a panelen belül görget, vízszintes túlcsordulás
  nincs (720p–4K, 21:9).
- **Cím:** súlykontraszt (`CÉLPONT` 800 + `szerkesztő` 300, halvány) + márkalogó + `//` + a piszkozat azonosítója.
- **Kompakt eszközpanel:** a szekciók bal oldali 3px rule-lal csoportosítva, mezők és gombok `--chip-h` magasak,
  szegmentált választók (7.12) a módhoz / eszközhöz / tengelyekhez, a közös `Select` a snap-lépésekhez és a típushoz,
  tabok (`sf-tabs`), `sf-kv` sorok az élő értékeknek. Aktív = akcentus-inverzió, a panel a játékos akcentusát követi.
- **Nincs billentyű-súgó** a panelen (0/12); a kiosztás a docs/target.md-ben. A kódmező monospace, csak olvasható,
  kijelölhető (kézi másolás tartaléka). Hibajelzés inverz sávban, ikon + szöveg.
- **Szabad nézet:** a panel `.55` opacitással, nem fog egeret; középen vékony célkereszt (akcentus), találat nélkül
  halványabb. **Elhelyezés:** alul középen kis csík (`ELHELYEZÉS // DOBOZ` + találat / hiba), `pointer-events: none`.
  **Teszt:** a panel helyett jobb felül keskeny csík jobb oldali rule-lal: `TESZT // id`, az okok ikon + szöveg sorai,
  a sikeres teszt-interakció inverz sávban (3 s).
- **Világbeli rajz (nem NUI):** drótváz és hatótáv-kör az akcentusszínnel; a gizmo tengelyei **kivételesen**
  X piros / Y zöld / Z kék – funkcionális fejlesztői információ, csak ebben az eszközben (`Editor.AxisColors = 'mono'`
  → csak akcentus, a feliratok maradnak); a játékosok célzó körei nem változnak.

### 8.19 Halálképernyő (`sf_health`, 2026-09-28)

Tulajdonosi döntés: a `/respawn` parancs helyett. **Passzív** teljes képernyős réteg (nincs fókusz, nincs egér), csak
`DOWNED` / `DEAD` állapotban.

- Háttér: `--vignette` + alulról sötétedő gradiens (DEAD-nél erősebb); a képernyő közepe szabad.
- Alul középen, a safe area-n belül: display cím 800 (`ELHUNYTÁL`, illetve `ESZMÉLETLEN` + ghost `állapot`),
  alatta egy `--chip-h` magas sáv `--surface-1` háttérrel és bal rule-lal: `ELVÉRZÉS // 04:32` vagy
  `ÚJRAÉLEDÉS // 02:10` (a szám `--fs-h4` 800, tabular).
- A várakozás lejártával a sáv: **billentyűsapka** (`sf-key`, akcentus-kitöltés, a játékos aktuális FiveM-kiosztása,
  alap `E`) + `ÚJRAÉLEDÉS`, aktív (akcentus) rule-lal. **Ez a 12. szabály tulajdonosi kivétele**: a billentyű az
  egyetlen módja az újraéledésnek, ezért látszik.
- Elutasított kérésnél egy rövid mondat alatta, 4 mp-ig. Belépés: opacity (`--dur-slow`), a cím clip-reveal.

### 8.20 Admin panel: Parancsok és Szolgálati helyek (`sf_admin_menu`, 2026-09-28)

- **Parancsok:** bal oldalt a parancsok listája (tile-szerű sorok `--surface-1` háttérrel, ikon + nagybetűs cím +
  `/parancs` kisbetűs alcím; a kiválasztott akcentus-inverzió), jobbra a kiválasztott parancs kártyája: Művelet
  (közös `Select`), a művelet mezői (input / `Select` / textarea), egy primary gomb a művelet nevével (veszélyesnél
  danger + megerősítő ablak), alatta a kimenet `am-json` blokkban. Keskeny nézetben a lista a kártya fölé kerül.
- **Szolgálati helyek:** munkák és frakciók külön kártyán, táblázat (pont, gazda, hely, sugár, forrás), `Pont
  lerakása ide` és törlés gomb.

### 8.21 Dashboard: Munka és Bejelentések (`sf_dashboard`, 2026-09-28)

- **Munka:** a Frakció lap mintája: munkaválasztó (ha több van), összesítő kártya két oszlopban (`db-kv`), műveletek
  (Aktívvá tétel primary, Kilépés danger + megerősítés), alatta underline tabok: Alkalmazottak / Felvétel / Rangok.
- **Bejelentések:** két oszlop: bal oldalt az új bejelentés űrlapja és a saját lista (sorok, a kiválasztott
  akcentus-inverzió), jobbra a kiválasztott ügy szála (üzenetek `--surface-1` blokkokban, a saját üzenet aktív
  rule-lal, a stábé tompított rule-lal; „Te” / „Stáb”), alatta válaszmező.

### 8.22 MDT: Engedélyek lap (`sf_mdt`, 2026-09-28)

A többi MDT-laphoz hasonló `Sheet`: Művelet (Kiadás / Felfüggesztés / Visszaállítás / Bevonás / Napló), típus,
kategória („Az egész engedély” is), felfüggesztésnél perc, indoklás (`TextArea` számlálóval). A napló `mdt-mini`
lista. A kiadás csak a kiadható típusokat kínálja.

### 8.23 Munkaügyi központ pult (`sf_jobs`, 2026-09-28)

Jobbra zárt panel (`sf-window`, `--surface-2`, `--vignette-panel`) a safe area-n belül, balról jobbra sötétedő
gradiens mögötte; a klerk és a világ középen látható marad. Titlebar: split cím `MUNKAÜGYI` + `KÖZPONT`, alcím a
munkák száma (`2 / 3`). Két szakasz nagybetűs, tercier címmel: „Elérhető munkák” és „Munkáim”; sorok `--surface-1`
háttérrel és bal rule-lal (cím `--fs-h4` 700 nagybetű, leírás body, meta sor label). Sor végén egy gomb: Felvétel
(primary) / Leadás (danger, megerősítő ablak), a már felvett munkánál `Felvéve` badge. Belépés jobbról (9.2).

## 9. Mozgás

### 9.1 Tokenek

| Token | Érték | Használat |
|---|---|---|
| `--ease-out` | `cubic-bezier(.16,1,.3,1)` | belépés, reveal, csúszás |
| `--ease-in` | `cubic-bezier(.7,0,.84,0)` | kilépés |
| `--ease-inout` | `cubic-bezier(.65,0,.35,1)` | letterbox, kamera-szinkron |
| `--dur-instant` | 80ms | hover |
| `--dur-fast` | 160ms | toggle, press, HUD elrejtés, dropdown lista nyitás |
| `--dur-base` | 320ms | panel be, tab vonal |
| `--dur-slow` | 600ms | képernyőváltás, stat bar töltés |
| `--dur-cinematic` | 1200ms | letterbox, loading logó, hero név |

### 9.2 Minták

- **Belépés:** opacity 0 → 1 + `1.6rem` eltolás a rögzítő szél felől (bal zóna balról, jobb zóna jobbról, alsó alulról).
- **Hero szöveg:** `clip-path: inset(100% 0 0 0)` → `inset(0)`, `--dur-cinematic`.
- **Lista:** elemenként 40ms késleltetés, max. 8 elemig, utána egyszerre.
- **Számok:** hero értékek (ár, pénz) 600ms számláló animáció belépéskor.
- **Kilépés:** csak opacity, a belépés 60%-a. Utána `display: none`.
- **Tiltott:** bounce, elastic, 1.03-nál nagyobb scale, forgatás (kivéve shardok sodródása), végtelen animáció nem kritikus elemen.
- **Reduced motion:** legyen `Config.ReducedMotion` kapcsoló: bekapcsolva minden eltolás 0, minden időtartam max. 120ms.

---

## 10. Cinematic réteg

### 10.1 NUI oldal

| Elem | Hol | Leírás |
|---|---|---|
| Vignette | menük, showcase, multichar, loading | `--vignette` teljes képernyős réteg |
| Edge scrim | ahol szöveg ül világos világ fölött | `--scrim-edge` csak az érintett szélen |
| Letterbox | showcase, multichar, átvezetők | fekete sávok `7.5vh` magasan, `--dur-cinematic` alatt úsznak be |
| Grain | opcionális, loading és multichar | statikus SVG noise, opacity .04, `mix-blend-mode: overlay`, alapból kikapcsolva |
| Fade to black | képernyőváltások | teljes fekete réteg, 320ms ki / 480ms be |

**Miért nincs `backdrop-filter`:** a NUI egy átlátszó réteg a játék fölött, a `backdrop-filter` csak a DOM-ban mögötte lévő elemeket mossa el, a játékképet nem. Ráadásul drága. A „homályos háttér” hatást a kliens adja (10.2), a NUI csak sötétít.

### 10.2 Kliens oldal (Lua)

```lua
-- Menü megnyitása: elmosás + opcionális desaturáció
TriggerScreenblurFadeIn(400)
SetTimecycleModifier('<desaturáló modifier>') -- játékban tesztelve válaszd ki
SetTimecycleModifierStrength(0.4)

-- Menü bezárása
TriggerScreenblurFadeOut(300)
ClearTimecycleModifier()
```

```lua
-- Showcase kamera: tele + sekély mélységélesség
local cam = CreateCamWithParams('DEFAULT_SCRIPTED_CAMERA', x, y, z, 0.0, 0.0, heading, 35.0, false, 0)
SetCamUseShallowDofMode(cam, true)
SetCamNearDof(cam, 0.6)
SetCamFarDof(cam, 9.0)
SetCamDofStrength(cam, 1.0)
SetCamActive(cam, true)
RenderScriptCams(true, true, 800, true, true)

CreateThread(function()
    while showcaseActive do
        SetUseHiDof() -- minden frame-ben kell a sekély DOF-hoz
        Wait(0)
    end
end)
```

- Átvezetéshez: `DoScreenFadeOut(320)` → várakozás `IsScreenFadedOut()`-ra → csere → `DoScreenFadeIn(480)`.
- Menükben rejtsd el a natív HUD-ot és radart (`DisplayRadar(false)`, `HideHudComponentThisFrame`).
- A DOF távolságokat járműméret szerint hangold (boat, motor, kamion eltér).

---

## 11. Monokróm állapotkezelés

| Állapot | Jelölés |
|---|---|
| **Default** | alap felület és szöveg |
| **Hover** | + `--overlay-hover`, szöveg secondary → primary |
| **Focus (billentyűzet / kontroller)** | `outline: .2rem solid var(--accent); outline-offset: .2rem;` hero elemen sarokkonzol |
| **Active / selected** | akcentus-inverzió (`--accent` háttér, `--accent-contrast` tartalom; alapból fehér / fekete) |
| **Pressed** | + `--overlay-press`, 80ms |
| **Disabled** | opacity .3, `pointer-events: none`, és ha kell, szöveges ok |
| **Loading** | `.2rem` fehér vonal pásztáz a komponens tetején, vagy skeleton `rgba(255,255,255,.06)` sávokkal |
| **Siker** | 200ms inverz villanás + `✓` ikon + szöveg (`MEGVÁSÁROLVA`) |
| **Figyelmeztetés** | `⚠` ikon + fehér rule + opacity pulzálás 1 ↔ .45, 1.2s |
| **Kritikus / hiba** | inverzió + lépcsős pulzálás (`steps(2)`, 1s) + ikon + egyértelmű szöveg |
| **Alacsony HUD érték** | mint a kritikus, a küszöb konfigurálható (alap 20%) |

A siker-, figyelmeztetés-, kritikus és hiba-állapot is a játékos akcentusát használja (a „fehér” itt is az akcentus); a típusokat továbbra is ikon, rule-erősség, felület-opacitás és pulzálás különbözteti meg. A játékvilág elemei (blip, marker, jármű, ruha) nem a UI részei, ezekre a monokróm szabály nem vonatkozik.

---

## 12. Ikonográfia

- **Font Awesome 6 Free Solid**, helyi fájlból. Duotone, színes vagy outline keverés nincs.
- Méretek: 1.4 / 1.8 / 2.4 / 3.2rem. A szín a szöveg tokenjeit követi.
- Gyártó- és márkalogók: fehér monokróm SVG. Színes PNG konvertálása: `filter: brightness(0) invert(1);` (inverz állapotban: `brightness(0)`).
- Ikon egyedül csak tile-ban állhat. Listában és gombon mindig szöveggel együtt.

---

## 13. Szöveg és nyelv

- Alapnyelv a magyar, minden szöveg locale fájlból (`locales/hu.json`), semmi hardcode.
- Egy művelet neve az egész folyamatban ugyanaz: a `KIVÉTEL` gomb után a toast `Jármű kivéve`.
- Rövid, közvetlen feliratok. Üres állapotnál elég az állapot neve; nincs „itt jelennek meg”, „kattints”, „nyomd meg” vagy hasonló alapkezelési magyarázat.
- Hibaüzenet: mi történt és mit tegyen a játékos (`Nincs elég pénzed. Hiányzik: 1 250 $`). Bocsánatkérés nincs.
- Pénzformázás egységesen:

```js
export const money = (n) =>
  '$' + Math.floor(n).toString().replace(/\B(?=(\d{3})+(?!\d))/g, '\u00A0');

export const padDim = (value, len = 3) => {
  const s = String(Math.max(0, Math.round(value)));
  const zeros = '0'.repeat(Math.max(0, len - s.length));
  return `<span class="u-dim">${zeros}</span>${s}`;
};
```

---

## 14. Technikai szabályok (NUI)

**Alap:**
- `html, body { background: transparent; overflow: hidden; user-select: none; }`
- Minden elrejtett nézet `display: none` a kilépő animáció után (ne csak `opacity: 0`), így nem fogyaszt paint időt.
- Animálni csak `transform`, `opacity` és `clip-path` tulajdonságot szabad. `box-shadow`, `filter`, `width` animáció tilos.

**Közös tokenek több resource között:**
- Egy közös UI resource (pl. `ui-core`) szolgálja ki a `tokens.css`-t és a fontokat, a többi NUI így húzza be: `https://cfx-nui-ui-core/tokens.css`.
- A loading screen a saját resource-ában tartson másolatot, mert betöltéskor a közös resource még nem biztos, hogy elérhető.

**Loading screen:**

```lua
-- fxmanifest.lua
fx_version 'cerulean'
game 'gta5'

loadscreen 'html/index.html'
loadscreen_manual_shutdown 'yes'
loadscreen_cursor 'yes'

files { 'html/**' }
```

```js
window.addEventListener('message', (e) => {
  if (e.data.eventName === 'loadProgress') setProgress(e.data.loadFraction);
});
```

A kliens a spawn után hívja: `ShutdownLoadingScreenNui()`.

**HUD teljesítmény:**
- Az adatokat kötegelve küldd (egy `SendNUIMessage` / tick, csak változáskor).
- Frissítési intervallum konfigurálható (a referencia „Minőség / Teljesítmény” slidere szerint).

**Vezérlés:**
- Minden nézet billentyűzettel teljesen kezelhető, oktatósúgó nélkül.
- `SetNuiFocus` csak interaktív nézetben, ESC bezár és visszaadja a fókuszt.

---

## 15. Tokens.css (bemásolható alap)

```css
@font-face { font-family: "Montserrat"; font-weight: 300; src: url("fonts/Montserrat-Light.woff2") format("woff2"); }
@font-face { font-family: "Montserrat"; font-weight: 500; src: url("fonts/Montserrat-Medium.woff2") format("woff2"); }
@font-face { font-family: "Montserrat"; font-weight: 600; src: url("fonts/Montserrat-SemiBold.woff2") format("woff2"); }
@font-face { font-family: "Montserrat"; font-weight: 700; src: url("fonts/Montserrat-Bold.woff2") format("woff2"); }
@font-face { font-family: "Montserrat"; font-weight: 800; src: url("fonts/Montserrat-ExtraBold.woff2") format("woff2"); }

html { font-size: calc(100vh / 108); } /* 1rem = 10px @1080p */

:root {
  --font: "Montserrat", "Segoe UI", sans-serif;

  /* mono */
  --mono-0: var(--accent-text);
  --mono-100: #D9D9D9;
  --mono-300: #8A8A8A;
  --mono-600: #2E2E2E;
  --mono-800: #141414;
  --mono-1000: #000000;

  /* accent (2.5): runtime-overridden on <html> by sf_ui/react/accent.js */
  --accent: #FFFFFF;
  --accent-raw: #FFFFFF;
  --accent-rgb: 255,255,255;
  --accent-text: #FFFFFF;
  --accent-text-rgb: 255,255,255;
  --accent-contrast: #000000;
  --accent-contrast-rgb: 0,0,0;
  --accent-muted: rgba(var(--accent-rgb),.24);
  --accent-subtle: rgba(var(--accent-rgb),.10);

  /* text */
  --text-primary: rgba(var(--accent-text-rgb),1);
  --text-secondary: rgba(var(--accent-text-rgb),.62);
  --text-tertiary: rgba(var(--accent-text-rgb),.40);
  --text-disabled: rgba(var(--accent-text-rgb),.22);
  --text-ghost: rgba(var(--accent-text-rgb),.12);
  --text-inverse: var(--accent-contrast);

  /* surfaces */
  --surface-0: rgba(0,0,0,.35);
  --surface-1: rgba(0,0,0,.55);
  --surface-2: rgba(0,0,0,.72);
  --surface-3: rgba(10,10,10,.92);
  --surface-veil: rgba(var(--accent-rgb),.10);
  --overlay-hover: rgba(var(--accent-rgb),.08);
  --overlay-press: rgba(var(--accent-rgb),.16);
  --surface-active: var(--accent);

  /* lines */
  --line-hairline: rgba(var(--accent-rgb),.10);
  --line-soft: rgba(var(--accent-rgb),.24);
  --rule-muted: rgba(var(--accent-rgb),.28);
  --rule-active: var(--accent);
  --rule-strong: var(--accent);
  --rule-w: .3rem;

  /* scrims & shadows */
  --scrim-menu: rgba(0,0,0,.45);
  --scrim-edge: linear-gradient(to top, rgba(0,0,0,.7), transparent 40%);
  --vignette: radial-gradient(ellipse at center, transparent 45%, rgba(0,0,0,.65) 100%);
  --vignette-panel: 0 1.2rem 6rem .8rem rgba(0,0,0,.45);
  --shadow-text: 0 .2rem 1.2rem rgba(0,0,0,.45);
  --shadow-logo: 0 .8rem 4rem rgba(0,0,0,.35);
  --shadow-panel: 0 1.2rem 4rem rgba(0,0,0,.35);

  /* type */
  --fs-hero: 9.6rem;
  --fs-display: 6.4rem;
  --fs-title: 4rem;
  --fs-h2: 2.8rem;
  --fs-overline: 2rem;
  --fs-section: 1.8rem;
  --fs-h4: 1.6rem;
  --fs-body: 1.4rem;
  --fs-label: 1.2rem;
  --fs-micro: 1rem;

  /* space */
  --space-1: .4rem;  --space-2: .8rem;  --space-3: 1.2rem;
  --space-4: 1.6rem; --space-5: 2.4rem; --space-6: 3.2rem;
  --space-7: 4.8rem; --space-8: 6.4rem; --space-9: 9.6rem;
  --safe-x: 5vw;
  --safe-y: 6.5vh;

  /* sizes */
  --tile-l: 9.6rem; --tile-m: 7.2rem; --tile-s: 4.8rem; --tile-xs: 3.2rem;
  --card: 19.2rem;
  --chip-h: 3.2rem; --stat-h: 5.8rem; --btn-h: 4.4rem;
  --input-h: 4.8rem; --row-h: 5.6rem;
  --gap-tile: .8rem; --gap-card: 2rem;

  /* motion */
  --ease-out: cubic-bezier(.16,1,.3,1);
  --ease-in: cubic-bezier(.7,0,.84,0);
  --ease-inout: cubic-bezier(.65,0,.35,1);
  --dur-instant: 80ms;
  --dur-fast: 160ms;
  --dur-base: 320ms;
  --dur-slow: 600ms;
  --dur-cinematic: 1200ms;
}

html, body {
  margin: 0;
  background: transparent;
  overflow: hidden;
  user-select: none;
  font-family: var(--font);
  color: var(--text-primary);
  -webkit-font-smoothing: antialiased;
}

* { box-sizing: border-box; border-radius: 0; }
```

## 16. Alap motívum osztályok

```css
/* Split / ghost cím */
.ui-title { font: 800 var(--fs-title)/1 var(--font); text-transform: uppercase; }
.ui-title .is-light { font-weight: 300; }
.ui-title .is-ghost { font-weight: 300; color: var(--text-ghost); }
.ui-sep { font-weight: 300; color: var(--text-tertiary); margin: 0 .3em; }

/* Shared BrandLogo; source asset: dept-logo.svg. */
.ui-brand-logo { display:inline-block; width:1em; height:1em; object-fit:contain; flex-shrink:0; margin-right:.25em; }


/* Overline */
.ui-overline { font: 600 var(--fs-overline)/1 var(--font); letter-spacing: .2em; text-transform: uppercase; }

/* Függőleges rule */
.ui-rule { border-left: var(--rule-w) solid var(--rule-muted); padding-left: var(--space-5); }
.ui-rule--end { border-left: 0; border-right: var(--rule-w) solid var(--rule-muted); padding: 0 var(--space-5) 0 0; text-align: right; }
.ui-rule.is-active { border-color: var(--rule-active); }

/* Tile */
.ui-tile {
  display: grid; place-items: center;
  width: var(--tile-l); height: var(--tile-l);
  background: var(--surface-1); color: var(--text-primary);
  font-size: calc(var(--tile-l) * .25);
  transition: background-color var(--dur-fast) var(--ease-out), color var(--dur-fast) var(--ease-out);
}
.ui-tile:hover { background-image: linear-gradient(var(--overlay-hover), var(--overlay-hover)); }
.ui-tile.is-active { background: var(--surface-active); color: var(--text-inverse); }
.ui-tile:disabled, .ui-tile.is-disabled { opacity: .3; pointer-events: none; }

/* Gombok */
.ui-btn {
  height: var(--btn-h); padding: 0 2.4rem; border: 0;
  font: 700 var(--fs-label)/1 var(--font); letter-spacing: .06em; text-transform: uppercase;
  background: var(--surface-1); color: var(--text-primary);
}
.ui-btn--primary { background: var(--mono-0); color: var(--text-inverse); }
.ui-btn--ghost { background: transparent; color: var(--text-secondary); }
.ui-btn--ghost:hover { color: var(--text-primary); }

/* Legacy KeyHint compatibility only; unused in owned panels. */
.ui-key {
  display: inline-flex; align-items: center; justify-content: center;
  min-width: 2.8rem; height: 2.2rem; padding: 0 .7rem;
  background: var(--mono-0); color: var(--mono-1000);
  font: 700 var(--fs-micro)/1 var(--font); letter-spacing: .04em; text-transform: uppercase;
  box-shadow: inset 0 -.2rem 0 rgba(0,0,0,.28);
}

/* Sarokkonzolok */
.ui-brackets { position: relative; }
.ui-brackets::before, .ui-brackets::after {
  content: ""; position: absolute; width: 3.2rem; height: 3.2rem;
  border: var(--rule-w) solid var(--mono-0); pointer-events: none;
}
.ui-brackets::before { top: -1.2rem; right: -1.2rem; border-left: 0; border-bottom: 0; }
.ui-brackets::after { bottom: -1.2rem; left: -1.2rem; border-right: 0; border-top: 0; }

/* Label / value */
.ui-meta { font: 600 var(--fs-label)/1.2 var(--font); text-transform: uppercase; }
.ui-meta > span:first-child { color: var(--text-tertiary); font-weight: 500; margin-right: .4em; }

/* Segédek */
.u-dim { color: var(--text-disabled); }
.u-num { font-variant-numeric: tabular-nums; }
.u-shadow { text-shadow: var(--shadow-text); }

/* Cinematic rétegek */
.fx-vignette { position: fixed; inset: 0; background: var(--vignette); pointer-events: none; }
.fx-letterbox::before, .fx-letterbox::after {
  content: ""; position: fixed; left: 0; right: 0; height: 7.5vh; background: #000;
  transition: transform var(--dur-cinematic) var(--ease-inout); z-index: 50;
}
.fx-letterbox::before { top: 0; transform: translateY(-100%); }
.fx-letterbox::after { bottom: 0; transform: translateY(100%); }
.fx-letterbox.is-on::before, .fx-letterbox.is-on::after { transform: translateY(0); }

/* Belépés */
@keyframes ui-in-left { from { opacity: 0; transform: translateX(-1.6rem); } to { opacity: 1; transform: none; } }
@keyframes ui-in-right { from { opacity: 0; transform: translateX(1.6rem); } to { opacity: 1; transform: none; } }
@keyframes ui-reveal { from { clip-path: inset(100% 0 0 0); } to { clip-path: inset(0); } }
@keyframes ui-critical { 50% { background: var(--mono-0); color: var(--mono-1000); } }
```

---

## 17. Do / Don't

| ✅ Do | ❌ Don't |
|---|---|
| Fehér részt tokenből festj (`--mono-0`, `--text-*`, `--accent*`), hogy kövesse az akcentust | Beégetett `#fff` / hex színt használj, vagy a sötét felületeket színezd |
| Súlykontraszttal építs címet | Minden szöveget ugyanazzal a súllyal szedj |
| Blokkokat függőleges rule-lal csoportosíts | Körbekeretezd a paneleket |
| Hagyd szabadon a képernyő közepét | Tegyél panelt a jármű vagy karakter elé |
| A játékot kliens oldalon mosd el | Használj `backdrop-filter`-t |
| Figyelmeztetést ikon + szöveg + pulzálás jelezzen | Pirossal jelezz hibát |
| Rövid műveletnevek és × bezárógomb | Alapkezelési magyarázatok, ESC-feliratok, billentyűsúgók |
| Lassú, expo-out mozgást használj | Bounce vagy elastic easinget |
| Egy hero elemet tegyél egy képernyőre | Több nagy, versengő címet |
| Márkalogót fehér monokrómban mutass | Eredeti színes logókat |

---

## 18. Ellenőrzőlista új képernyőhöz

- [ ] Nincs beégetett `#fff` / `rgba(255,255,255,…)`: minden fehér rész tokenből (`--mono-0`, `--text-*`, `--line-*`, `--accent-text`) jön, így követi az akcentust; a logó maszk, nem `<img>`.
- [ ] Aktív kitöltésen `--accent-contrast` a szöveg; fehér, lila, sárga és egy nagyon sötét egyéni színnel is ellenőrizve.
- [ ] Csak tokeneket használ, nincs hardcode hex / px.
- [ ] Minden elem a safe area-n belül, a közép szabad.
- [ ] Pontosan egy hero elem van.
- [ ] Az aktív állapot inverz, a fókusz billentyűzettel látható.
- [ ] Nincs billentyűsúgó; × bezárógomb és ESC működik.
- [ ] Nincs `backdrop-filter`, nincs radius.
- [ ] Belépő / kilépő animáció a 9. fejezet szerint, kilépés után `display: none`.
- [ ] Szövegek locale fájlból, Ő / Ű rendben, hosszú magyar szöveg nem törik szét.
- [ ] 1080p, 1440p és 21:9 felbontáson ellenőrizve.
- [ ] Kliens oldali blur / DOF / fade be- és kikapcsol a nézettel együtt.
