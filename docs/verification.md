# Ellenőrzési jegyzőkönyv

Dátum: **2026. november 6.** Környezet: Windows 11 x64, CPython 3.12.10,
PySide6 6.12.0, pytest 9.2.0, PyInstaller 6.22.3.

## Ténylegesen lefuttatott ellenőrzések

| Ellenőrzés | Eredmény |
| --- | --- |
| `python -m pytest -q` a kiadási mappában | **222 passed in 11.87s**, nincs kihagyott vagy sikertelen teszt |
| `build.bat` teljes telepítés/teszt/build folyamata | Sikeres; későbbi javítások után a végleges EXE ugyanazzal a PyInstaller-konfigurációval újraépítve |
| `tools/check_exe.py` a végleges binárison | **15 sikeres integrációs eset**, teljes naplóegyezés, 0 kilépési kód, üres stdout/stderr |
| Önálló EXE a forrásfától elkülönítve | Az EXE-t ideiglenes mappába másolva, onnan futott mind a 15 eset |
| `tools/check_exe_gui.py` a végleges binárison | Valódi Windows Qt-főablak létrejött, WM_CLOSE után szabályos kilépés **0** kóddal |
| Tömeges futtatás Python-motorral | 2 bemenet, ZIP gyökerében 2 megfelelő nevű kimenet |
| Tömeges futtatás `--exe dist/robot.exe` módban | Ugyanaz a 2 bemenet, a kimenetek bájtról bájtra egyeznek a Python-futáséval és az elvárt eredménnyel |
| `tools/capture_gui.py` | Tizenhárom tényleges Qt-képernyőkép: normál nézetek, blokkos nyomkövetés és a szintaxissegéd két méretben |
| `tools/capture_game.py` | Tíz további Qt-képernyőkép: 3 ablakméret, nyomkövetés, kész futás, fordulás, blokkok két méretben, hibás kód és visszaváltás |
| Szintaxissegéd példái | Mind a 15 másolható program sikeresen fut; a kiírt értékek egyeznek a magyarázattal |
| Belső nézet szélső térképméretekkel | 1×1 és 15×15 térkép sikeresen kirajzolva; a felfedezettség változatlan |
| PDF bemutatóprogram | 64 feldolgozott sor, 4 arany, konzol `4`, végpozíció (3,9), szenzor fal |
| PDF kézi vezérlés | A controlleren át az összes **8** arany begyűjtve, falnál megáll, kézi műveletek nem bővítik a naplót |
| `dist/project.zip` beadandócsomag | 74 fájl; ZIP CRC-ellenőrzés sikeres, a csomagolt források és EXE pontosan egyeznek a kiadási mappával |
| Egyedi robotikon | A csapat PNG-je változatlan bájtokkal szerepel a forrásban és az EXE-ben; normál térképen és minitérképen ellenőrzött megjelenítés |

A GUI-indítási ellenőrzés külön, nem látható Windows-asztalt hozott létre;
nem nyúlt a felhasználó meglévő ablakaihoz. A Qt-widget tesztek és a képernyőképek
offscreen platformon futottak, explicit betöltött rendszerfontokkal.

## A tesztek által lefedett követelmények

- Teljes nyelvtan, azonosítók és kulcsszavak kis-/nagybetű-kezelése, 0–100 literál,
  különböző behúzásszélességek, üres törzsek, else társítás, három vezérlőszint.
- Minden aritmetikai, összehasonlító és logikai művelet, rögzített változótípus,
  globális változóélettartam és a sikertelen értékadás mellékhatásmentessége.
- Mind a hét hibakód, balról jobbra azonnali operandusellenőrzés, nem rövidzáras logika,
  API-paraméter feloldási hiba, kiértékelt paraméterek és visszatérési értékek naplója.
- Minden térképszimbólum és irány, többmezős mozgás, részleges haladás ütközésig,
  négy balfordulat, aranybányászás, felfedezés és a szenzor kijelzésének mellékhatásmentessége.
- PDF hivatalos naplópéldája, while-visszaugrás és else-sor, üres program,
  futásonkénti felülírás, lépésenként olvasható fájl, EOR és limit elválasztása.
- Pontosan 1000 sor, 1001. sor megakadályozása, hiba az 1000. soron,
  az 1000. sorra eső végső hamis while-feltétel, else beszámítása a limitbe.
- 8193 számjegyű egész kiírása, a CPython alapértelmezett konverziós határán túl.
- Forrás ↔ AST oda-vissza átalakítás, nem lineáris blokképítés a PDF sorrendjében,
  beszúrás minden támogatott helyre, részfatörlés, visszavonás/újraalkalmazás.
- Tényleges Qt-párbeszédablakkal blokkbeszúrás; azonnali forrásszinkron;
  hibás változónév, összetett kifejezés vagy új sor visszautasítása simpleval mezőben.
- Időzített GUI-futás, szünet/folytatás, léptetés, változólista, sor kiemelése,
  kézi megszakítás, alaphelyzet, ismételt futás, hiba- és limitkijelzés.
- Eredeti térkép mentése a robot megváltozott állapota után is.
- Szöveges gépelés, automatikus és kijelöléses behúzás, kurzor megőrzése.
- Szöveg/blokk kétirányú szinkron és közös visszavonás/újraalkalmazás.
- Induláskor blokkos szerkesztő, szöveges módra váltás a Kód füllel; a nyomkövetés megtartja a választott fület.
- Keresés ékezet és kis-/nagybetű nélkül, hibakódkeresés, üres találat, pontos kódmásolás és beillesztés.
- A nem modális szintaxissegéd újranyitása megőrzi a keresést és változatlanul hagyja a futást, robotot, naplót és szerkesztőt.
- Félkész szöveg mentése és újranyitása, nem mentett módosítások védelme.
- Hibás szövegnél a korábbi érvényes program sem indul el, és a napló nem íródik felül.
- A PDF nem lineáris blokképítése az új GUI-n át, majd a teljes program léptetése.
- Játéknézet közben is azonos napló a csendes móddal, változatlan 1000 soros korlát.
- Nézetváltás közben megmaradó kód, kurzor, visszavonási előzmény, robot és futás.
- Fókuszhoz kötött billentyűs kézi vezérlés; gépelés nem mozgat, kézi mozgás nem naplóz.
- Négyirányú falvizsgálat, pályahatár, arany takarása, mellékhatásmentes kamerarajzolás.
- Változatlan világkép gyorsítótárazása, rejtett kameránál leálló animáció.
- `-q` külön folyamatban és `python -S` mellett, elérhető külső Python-csomagok nélkül.
- Tömeges feldolgozás: fájlnevek, ZIP-gyökér, kihagyásmentes számozás,
  korábbi ZIP megőrzése feldolgozási hiba esetén.

## Végleges bináris

- Fájl: `dist/robot.exe`
- Méret: **46 769 160 bájt**
- SHA-256: `6E62C53C9E44D42904A97FA658C3D481C73B9575EF4A6D83E92F5B715CD2B6BB`

A kiadási mappa forrásaiból újraépített EXE-n mind a 15 integrációs esetet és a Windows GUI
indítási/bezárási ellenőrzését ismét lefuttattuk; minden ellenőrzés sikeres.
Új build készítésekor a hash megváltozhat; a jegyzőkönyv az itt rögzített példányra vonatkozik.

A `dusza-release` önálló Git-repó. A források, tesztek és dokumentáció mellett
a `dist/robot.exe` és a `dist/project.zip` is verziókövetett. A virtuális környezet,
gyorsítótárak, ideiglenes munkafájlok és futási naplók nem részei a kiadásnak.
Az `ai.md` nyilatkozat az utólagos felületegyszerűsítést és játéknézetet is tartalmazza.

## Képernyőképek és használhatóság

Megtekintett képek: 1000×680, 1080×720, 1440×900 és 1920×1080 szöveges editor;
1440×900 nyomkövetési és befejezett állapot; 1000×680 és 1440×900 blokkos nézet;
1000×680 hibás és üres program. A feliratok olvashatók, a szenzor és aranyszámláló
a modellből frissül. A kézi vezérlés minden vizsgált méretnél a képernyőn marad.
Hosszú programnál a kód és a blokkfa, kis ablakban a változólista görgethető.
A szintaxissegéd 940×650 és 700×460 méretben ellenőrzött; témalistája és tartalma
görgethető. Képernyőkép: [szintaxissegéd](images/szintaxis.png).
A belső nézet 1000×680, 1440×900 és 1920×1080 méretben is ellenőrzött.
A kód bal alul, a térkép jobb felül, a kézi vezérlés és a futási fülek jobb alul
látszanak. A normál nézetre visszatérés után a változótábla ismét látható.
Hibás kód mellett is elérhető a nézetváltás, a futtatás viszont letiltott.
Blokkos módban a játék szerkesztőpanelje magasabb; a legkisebb ablakban is legalább
három blokk sora és az élő forrásnézet egyszerre elérhető.
Tervezési és javítási részletek: [design.md](design.md).

## Ismert korlátok és még szükséges beadási lépések

1. A csapatnak kiadandó hivatalos versenybemenetek nem álltak rendelkezésre.
   Az azokon elért eredmény és a 300 pont nem igazolható előre.
2. A `bemutato.mp4` felvétel még nem készült el. A teljes, pontonkénti felvételi
   ellenőrzőlista elkészült, de nem helyettesíti a tényleges videót és hangalámondást.
3. Az `ai.md` pontos modellkiadását és Codex kliensverzióját a csapatnak kell
   ellenőriznie és kitöltenie. Ismeretlen adatokhoz nincs kitalált verziószám.
4. Nem történt versenybeadás vagy SFTP-feltöltés. A helyi mintakimenetekből készült ZIP
   kizárólag ellenőrzés, nem hivatalos versenyeredmény.
5. A PDF által előírt blokkos mód az alapértelmezett, a szöveges editor a Kód fülön
   választható. A bemutató blokképítését a Blokkok fülön kell elvégezni.
   Drag-and-drop nincs; a menük és beszúrási pozíciók biztosítják a kért műveleteket.
6. A felület Windows asztali méretekre készült. Más OS-en, nagyobb DPI-skálázásokon,
   illetve más Python/Qt-verziókkal nem történt teljes ellenőrzés.
7. A játéknézet szoftveresen rajzolt, retro belső nézet. A képsebesség gépfüggő;
   az animáció nem hajt végre utasításokat, és nem módosítja a robotot vagy a napló tartalmát.

A végleges tesztkészletben nincs ismert bukó teszt vagy igazolt nyelvi eltérés.
A PDF-ben talált értelmezési bizonytalanságokat a [requirements.md](requirements.md)
rögzíti; ez nem állítja, hogy a szervezők minden ilyen esetben ugyanezt az értelmezést választják.
