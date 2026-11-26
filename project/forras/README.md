# Dusza release — MineScript IDE és robotszimulátor

Magyar nyelvű, sötét témájú Windows-alkalmazás a Dusza Árpád Országos Programozói
Emlékverseny 2026/2027. I. fordulójának `Robotszimulátor.pdf` feladatához.

A program saját MineScript-értelmezőt, szöveges és blokkos szerkesztőt, robot- és
térképszimulációt, élő naplózást és valódi soronkénti nyomkövetést tartalmaz.
A motor kizárólag a Python standard libraryre támaszkodik; a grafikus felület PySide6.

A kiadási repó gyökerében a feltöltésre kész `project.zip` található.
A ZIP `forras/` mappája tartalmazza a teljes fejlesztői projektet, teszteket és
dokumentációt; a `bin/robot.exe` az önálló Windows-alkalmazás. Ez az útmutató
a forrásmappa használatát írja le. Innen az újracsomagolás eredménye `dist/project.zip`.

![Alapértelmezett játéknézet, mozgatható programszerkesztővel](docs/images/jateknezet.png)

![A MineScript IDE szerkesztőnézete nyomkövetés közben](docs/images/nyomkovetes.png)

## Indítás

Az elkészített önálló alkalmazás: **`dist/robot.exe`**. Python telepítése nélkül használható.
Ha a `project.zip` beadandócsomagot bontod ki, a kész alkalmazás a `bin/robot.exe`,
a teljes fejlesztői projekt pedig a `forras/` mappában található. A kötelező
magyar `build.md` és `ai.md`, valamint a rövid indítási útmutató a ZIP gyökerében van.
Az alábbi fejlesztői parancsok a repó gyökeréből, illetve a kibontott `forras/`
mappából értendők; a kész bináris a beadandó gyökeréből `.\bin\robot.exe` néven indul.

```powershell
.\dist\robot.exe examples\input_video.txt output_video.txt
.\dist\robot.exe -q examples\input_001.txt output_001.txt
```

Paraméterek nélkül egy előre megírt mintaprogram nyílik meg. A `run.bat` a Python-forrást indítja.

```powershell
.\run.bat
.\run.bat examples\input_video_complete.txt output_video.txt
```

A függőségek telepítéséhez kattints duplán az **`install.bat`** fájlra.
Python 3.11 vagy újabb verzió szükséges; a telepítő létrehozza a helyi `.venv`
környezetet, és telepíti a program, a tesztelés és az EXE-készítés függőségeit.
Ezután a **`run.bat`** indítja a programot.

Parancssorból, illetve teszteléshez:

```powershell
.\install.bat --no-pause
.\.venv\Scripts\python.exe main.py
.\.venv\Scripts\python.exe -m pytest -q
```

Ahol a `python` parancs elérhető, a `python main.py` is használható. A tesztelt gépen
a Python-indító `py`, az interpreter pedig `.venv\Scripts\python.exe` néven érhető el.

## A felület használata

Az alkalmazás **játéknézetben indul**. Bal alul alapértelmezetten a **Blokkok** fül nyílik meg. Mellette a **Kód** fülön
ugyanaz a MineScript-program közvetlenül, szövegként is szerkeszthető.
Jobb felül a térkép, a szenzor és az aranyszámláló látható.
A jobb alsó panelen a konzol, a napló és a változók fülei találhatók.
A panelek az ablakhoz igazodnak: laptopon kevesebb a térköz, nagy kijelzőn a
panelek, betűk és vezérlők együtt nőnek. A fő vezérlők 960×540-es logikai
ablakmérettől elérhetők; a futtatási gombok szükség esetén két sorba rendeződnek.
A Windows kijelzőméretezését a Qt automatikusan követi. Induláskor az ablak a
kijelző használható területéhez igazodik; maximalizálva több hely jut a munkára.

A felület a mellékelt **design.md** alapján készült: fekete hátterek, szögletes
vezérlők, Montserrat feliratok és fehér alapértelmezett kiemelés. A felső fejléc
háttér nélkül jelenik meg; a szerkesztő, térkép és futási panel áttetsző
üveghátteret, enyhe háttérelmosást és finom fényes peremet kapott.

A mentés, megnyitás, futásvég és hibák felül, középen megjelenő értesítést adnak.
Legfeljebb három látszik egyszerre; az ismétlődők számlálót kapnak. Az üzenetek
automatikusan eltűnnek, és nem akadályozzák a gépelést vagy a kattintást.
Az értesítések a választott akcentusszínt követik; a típusukat ikon és cím jelzi.
A mögöttes bányakép mozog és frissül, a kód és a vezérlők élesek maradnak.
A **Megjelenés**
gombbal kilenc alapszín, saját hexadecimális szín és csökkentett kameramozgás
választható. A beállítások megmaradnak a következő indításra. A kód fehér,
az eredeti robotikon és a bánya színei változatlanok. A program natív Qt-alkalmazás.

Nyisd meg a bemenetet, építsd fel blokkokból vagy írd be a programot, majd válaszd
a **Futtatás** vagy **Léptetés** gombot. A nyomkövetés megtartja a választott fület.
A Kód fülön a Tab két szóközt szúr be, a Shift+Tab csökkenti a behúzást. Kijelölt sorok
együtt is behúzhatók. Az Enter megtartja a behúzást, if/while/else után pedig növeli.
A szintaktikai hiba a hibás sor kiemelésével jelenik meg. Félkész kód is menthető;
futtatni és blokkokkal szerkeszteni csak érvényes programot lehet. A nyelvtan szerint
a programban nincs üres sor, a tokenek között pontosan egy szóköz áll.

A szenzor lekérdezése Kód módban: `set arany to isThere 2` (kis i, nagy T).
Az `isThere` művelet, nem változónév; a paramétere nélkül a sor még hiányos.
A listában olvasható `2 — Aranyrög` magyarázatból a szöveges kódba csak a `2` kerül.

A **Blokkok** fül megőrzi a PDF 7. és 18. oldalán előírt vizuális szerkesztést,
a program szövege a mellette lévő **Kód** fülön érhető el. A szöveges szerkesztő kiegészíti ezt;
a versenybemutatóban továbbra is blokkokkal kell felépíteni a programot.

1. A **Blokkok** fülön kezdd a program építését.
2. Az **Új blokk** menüben válassz parancsot vagy vezérlőblokkot.
3. Állítsd be a beszúrás helyét: program vége, kijelölt elé/mögé, törzs/if ág vége,
   vagy else ág vége. A jobb egérgomb menüje ugyanezeket közvetlenül is felajánlja.
4. A párbeszédablak listáiból válaszd ki a paramétereket: 0–100 közötti számok,
   true/false és a programban szereplő változók. Új név vagy saját érték a mezőbe is írható.
   A `set` értékblokkjának típusa külön menüből választható: egyszerű érték, `isThere`,
   `not`, illetve valamennyi bináris művelet. A szenzor és fordulás értékei magyarázatot is kapnak.
5. Dupla kattintás vagy **Enter**: a kijelölt blokk paramétereinek szerkesztése.
6. **Delete**, vagy a helyi menü **Blokk és tartalmának törlése** művelete: teljes részfa törlése.
   **Ctrl+Z / Ctrl+Y**, illetve a szerkesztő **…** menüje: visszavonás / újraalkalmazás.

Üres vezérlőtörzs is megengedett. A `while megy` blokk létrehozható a `megy`
inicializálása előtt. A szerkesztő csak a nyelvtani szerkezetet ellenőrzi;
a nem inicializált változó és a rossz típus futásidejű hiba. Az azonosító
angol betűvel kezdődik, csak angol betűt és számjegyet tartalmazhat, és nem lehet
kulcsszó egyik kis- vagy nagybetűs változata sem. A vezérlőblokkok maximális mélysége három.

Mindkét szerkesztési mód közös visszavonási előzményt használ. A **Mentés** az eredeti
térképet és a szerkesztett programot egy közös bemeneti fájlba írja; a robot aktuális
helyzete és a már kibányászott arany nem írja felül a kiinduló térképet.
A mentés előbb ugyanabban a mappában ideiglenes fájlt készít, és csak sikeres
kiírás után cseréli le az eredetit. Sikertelen mentésnél a korábbi fájl megmarad,
a szerkesztő továbbra is mentetlenként jelöli a módosításokat.

A fejléc **Súgó** gombja vagy **F2** megnyitja a közös használati útmutatót és
szintaxissegédet; **F1** ugyanennek az első lépések oldalára visz. A **26 téma**
leírja a kezelést, blokképítést, fájlokat, hibakeresést, billentyűket és a teljes
MineScript-szintaxist, **15 másolható programmal**. A Használat, Szintaxis és Példák
szűrők szűkítik a témákat. A keresés ékezet és kis-/nagybetű nélkül is működik,
a címben egyező találatok előre kerülnek. A blokkablak **Szintaxis és példák** gombja
az adott utasítás vagy művelet magyarázatát nyitja meg.
A segéd írás közben nyitva maradhat; a **Példa másolása**
gomb után a Kód fülön Ctrl+V-vel illesztheted be a mintát. A másolás önmagában nem
módosítja vagy futtatja a programot.

![Választható blokkparaméterek és közvetlen szintaxissúgó](docs/images/blokk_valasztok.png)

## Futtatás és nyomkövetés

| Művelet | Billentyű | Viselkedés |
| --- | --- | --- |
| Futtatás | F5 | Új futás az eredeti térképről, üres változólistával |
| Nyomkövetés | F6 | Új futás, az első sor végrehajtása előtt megáll |
| Léptetés | F10 | Szükség esetén új nyomkövetést indít, majd egy forrássort dolgoz fel |
| Szünet / folytatás | F8 | A folyamatban lévő futás megállítása / folytatása |
| Leállítás | Shift+F5 | A futás megszakítása és a napló lezárása |
| Alaphelyzet | Ctrl+R | Robot, térkép és változók visszaállítása |
| Napló megnyitása | Ctrl+L | Az élő Napló fül kiválasztása az alkalmazáson belül |
| Súgó | F1 | Beépített használati útmutató |
| Szintaxissegéd | F2 | Kereshető MineScript-referencia, másolható kódmintákkal |

A **Lépésköz** beállítás az automatikus futás sorai közötti idő. A while-fej minden
feltételvizsgálata és a végrehajtott else sora külön lépés. A kiemelés a következő
végrehajtandó sort jelzi; hibánál a hibás sor erősebb kiemelést és külön hibaüzenetet kap. Befejezéskor az
utolsó feldolgozott sor marad kiemelve.

Az aktuális futás alatt egyik szerkesztő sem módosítható. A **Leállítás** után újra
szerkeszthető. Egy új **Futtatás** vagy **Nyomkövetés** mindig elölről indul, míg
a **Folytatás** megőrzi az aktuális állapotot.

Minden új futás felülírja a megadott naplófájlt. A napló lépésenként kiüríti a
fájlpuffert, így minden végrehajtott sor azonnal olvasható az output fájlban,
és az alkalmazás Napló fülén követhető, illetve másolható. Félbehagyott nyomkövetésnél
csak a végrehajtott sorok maradnak meg, `EOR` nélkül. A Leállítás, kézi vezérlés,
Alaphelyzet, másik bemenet megnyitása és az ablak bezárása sem ír hozzá zárójelölőt.
A Szünet/Folytatás ugyanazt a naplót folytatja. Normál befejezésnél és futási
hibánál `EOR` zárja. Ha az 1000. feldolgozott sor után újabb sor következne,
`INSTRUCTION_COUNT_LIMIT_EXCEEDED` zárja, `EOR` nélkül.
A naplóírás vagy a fájl lezárásának hibája leállítja a futást és hibajelzést ad;
ilyenkor nem jelenik meg sikeres befejezési értesítés. A hiba okának megszüntetése
után új futás indítható. A Napló és Konzol új sorai hozzáfűzéssel jelennek meg;
visszagörgetéskor és másoláshoz kijelöléskor a nézet nem ugrik a végére.

## Térkép és kézi irányítás

A **Játéknézet** gomb vagy **F9** a robot szemszögéből mutatja a bányát, retro
textúrázott falakkal, aranyrögökkel és a robot kezében gyémántcsákánnyal.
A fordulás 320 ms-os, finoman gyorsuló és lassuló átmenetet használ.
A vízszintes látómező alapból **95°**; a **Megjelenés → Látómező (FOV)**
csúszkával 70–110° között állítható, és a választás újraindítás után is megmarad.
A **Megjelenés → Grafika → Kímélő** kisebb részletességű kameraképet és körülbelül
30 FPS-re ütemezett kameramozgást használ. Az üveghatás megmarad; a tényleges
képsebesség a géptől függ. Az alapértelmezett **Normál** mód megtartja az eredeti
részletességet. A választás elmentődik, és futás közben is átállítható.
A kód bal alul, a felülnézeti térkép jobb felül, a kézi vezérlők és a
Változók/Konzol/Napló fülek jobb alul maradnak. Újabb F9 visszavált a normál editorra.
A kód, a visszavonási előzmények, a robot és a folyamatban lévő futás megmaradnak.

A csákány a csapat által megadott [Minecraft Diamond-Pickaxe](https://sketchfab.com/3d-models/minecraft-diamond-pickaxe-b1bc7d6a3db246d5b47449ae2b2706fd)
modellből készült: alkotója [Blender3D](https://sketchfab.com/Blender3D),
licence [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
A saját nézőpontból és matt világítással renderelt csákány a jobb alsó sarokban
látszik; a referencia szerinti fogás az alsó képszélen kívülre esik.
A csapat által véglegesített helyzet és forgatás a kiadás alapértelmezése,
új gépen is ugyanígy jelenik meg. A kézi beállítóeszköz már nincs a játékban.
Az eredeti modell és a részletes [grafikai forrásjegyzék](docs/assets.md) a csomag része.

![Gyémántcsákány a robot kezében, 95°-os látómezővel](docs/images/csakany.png)

### Panelek mozgatása, méretezése és elrejtése

- **Mozgatás:** húzd a panel címét; a fejlécet a MINE // SCRIPT feliratnál foghatod meg.
- **Méretezés:** húzd a jobb alsó sarok fogantyúját. A paneleknek használható minimális méretük van.
- **Elrejtés:** a panel × gombja, vagy a jobb felső **Panelek** menü jelölője.
- **Visszahozás:** a mindig elérhető **Panelek** menü, billentyűvel **F4**.
- **Teljes felület kapcsolása:** **F11**. Az egyenként elrejtett panelek beállítása megmarad.
- **Eredeti elrendezés:** Panelek → **Elrendezés visszaállítása** az aktuális nézethez.

A pozíciók, méretek és az egyenként elrejtett panelek automatikusan mentődnek;
a játék- és szerkesztőnézet külön elrendezést őriz. Kisebb ablakban a panelek
az ablakon belül maradnak. A panelek szándékosan egymásra is húzhatók;
a címre kattintás előrehozza őket. A kamera **Esc** gombja az elrejtett kódszerkesztőt,
a **Ctrl+L** az elrejtett naplópanelt is visszahozza. Elrejtés és átrendezés közben
a program futása változatlanul folytatódik.

![Áthelyezett és átméretezett panelek, elrejtett futási adatokkal](docs/images/egyeni_elrendezes.png)

Kattints a kameraképre a billentyűs kézi vezérléshez:

| Billentyű | Művelet |
| --- | --- |
| W / fel nyíl | Egy mező előre |
| A / bal nyíl | Balfordulat |
| D / jobb nyíl | Jobbfordulat |
| E / szóköz | Bányászás az aktuális mezőn |
| Esc | Kódpanel visszahozása és fókuszálása |

A szerkesztőbe gépelés nem mozgatja a robotot. A kézi billentyűk ugyanúgy
megszakítják a programot, mint a gombok, és nem írnak új műveletet a futási naplóba.
A kamera csak megjelenít: nem fedez fel mezőket és nem változtat a játékszabályokon.
A nyomkövetés, a Blokkok fül és a napló megnyitása mindkét nézetben működik.

A robotot a csapat által megadott kép (`gui/assets/robot.png`) jelöli a térképen
és a játéknézet minitérképén. A karakter mellett lévő nyíl mutatja az irányát;
a rombusz az arany, a téglalap a fal. Az ikon az EXE-be is be van csomagolva.
Az ismeretlen mezők halványabbak.
A meglátogatott vagy `isThere` hívással megvizsgált mező felfedezett.
A szenzor kijelzése önmagában nem módosítja a felfedezettséget.

Az **Előre**, **Balra**, **Jobbra**, **Bányászás** gomb az aktuális robotot vezérli.
Az első kézi művelet megszakítja a programot, de a robot a jelenlegi helyén marad.
A kézi műveletek nem kerülnek a naplóba. Falnál a robot megáll, a program nem omlik össze.

## Példák és tömeges futtatás

- `examples/input_001.txt`: a PDF 11–12. oldali hivatalos naplópéldája.
- `examples/expected_001.txt`: az ehhez tartozó pontos elvárt napló.
- `examples/input_video.txt`: a PDF 17. oldalának térképe, üres programmal.
- `examples/input_video_complete.txt`: ugyanaz a térkép a bemutató teljes programjával.
- `examples/input_demo.txt`: a paraméter nélküli indítás mintája.

```powershell
.\.venv\Scripts\python.exe tools\run_batch.py C:\verseny\bemenetek --zip results.zip
.\.venv\Scripts\python.exe tools\run_batch.py C:\verseny\bemenetek --exe dist\robot.exe --zip results.zip
```

Az alapértelmezett tömeges futtató ugyanazt a `run_quiet` függvényt használja, mint
a `-q` kapcsoló; nincs külön végrehajtási algoritmusa. Az `--exe` minden bemenethez
külön `robot.exe -q` folyamatot indít. A számozás kihagyásmentességét ellenőrzi.
A ZIP gyökerébe `output_001.txt`, `output_002.txt` stb. kerül. Sikertelen feldolgozáskor
a korábbi ZIP nem íródik felül.

## Felépítés és ellenőrzés

- `core/`: nyelvtan, AST, robotmodell, szigorú típuskezelés, léptethető interpreter,
  naplózó és tranzakciós blokkszerkesztő-modell. Nincs Qt-import.
- `gui/`: a modellből dolgozó PySide6-nézetek.
- `services/`: csendes futtatás és QTimer-alapú GUI-vezérlés.
- `tests/`: nyelvi, robot-, napló-, CLI-, szerkesztő-, Qt- és videóforgatókönyv-tesztek.
- `tools/`: build-ellenőrzés, képernyőképek, tömeges futtatás és beadandó-csomagolás.

A követelmények tételes megfeleltetése és a PDF kétértelműségeinek kezelése:
[docs/requirements.md](docs/requirements.md). Az aktuális vizsgálat és beadási teendők:
[docs/pdf-audit.md](docs/pdf-audit.md). A videóhoz:
[docs/video_checklist.md](docs/video_checklist.md). A tényleges ellenőrzési eredmények:
[docs/verification.md](docs/verification.md). A build részletei: [build.md](build.md).

A hivatalos, csapatnak kiadott versenybemenetek nincsenek ebben a projektben;
ezeken még külön le kell futtatni a programot. A bemutatóvideót a csapatnak kell
felvennie, a kihívást bemutató részhez saját hangalámondással. A teljes pontszám
előzetesen nem igazolható.
