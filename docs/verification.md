# Ellenőrzési jegyzőkönyv

Dátum: **2026. november 6.** Környezet: Windows 11 x64, CPython 3.12.10,
PySide6 6.12.0, pytest 9.2.0, PyInstaller 6.22.3.

## Ténylegesen lefuttatott ellenőrzések

| Ellenőrzés | Eredmény |
| --- | --- |
| `python -m pytest -q` a kiadási mappában | **171 passed in 7.55s**, nincs kihagyott vagy sikertelen teszt |
| `build.bat` teljes telepítés/teszt/build folyamata | Sikeres; későbbi javítások után a végleges EXE ugyanazzal a PyInstaller-konfigurációval újraépítve |
| `tools/check_exe.py` a végleges binárison | **15 sikeres integrációs eset**, teljes naplóegyezés, 0 kilépési kód, üres stdout/stderr |
| Önálló EXE a forrásfától elkülönítve | Az EXE-t ideiglenes mappába másolva, onnan futott mind a 15 eset |
| `tools/check_exe_gui.py` a végleges binárison | Valódi Windows Qt-főablak létrejött, WM_CLOSE után szabályos kilépés **0** kóddal |
| Tömeges futtatás Python-motorral | 2 bemenet, ZIP gyökerében 2 megfelelő nevű kimenet |
| Tömeges futtatás `--exe dist/robot.exe` módban | Ugyanaz a 2 bemenet, a kimenetek bájtról bájtra egyeznek a Python-futáséval és az elvárt eredménnyel |
| `tools/capture_gui.py` | Öt tényleges Qt-képernyőkép elkészült, mind megtekintve |
| PDF bemutatóprogram | 64 feldolgozott sor, 4 arany, konzol `4`, végpozíció (3,9), szenzor fal |
| PDF kézi vezérlés | A controlleren át az összes **8** arany begyűjtve, falnál megáll, kézi műveletek nem bővítik a naplót |
| `dist/project.zip` beadandócsomag | 62 fájl; ZIP CRC-ellenőrzés sikeres, a csomagolt források és EXE pontosan egyeznek a kiadási mappával |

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
- `-q` külön folyamatban és `python -S` mellett, elérhető külső Python-csomagok nélkül.
- Tömeges feldolgozás: fájlnevek, ZIP-gyökér, kihagyásmentes számozás,
  korábbi ZIP megőrzése feldolgozási hiba esetén.

## Végleges bináris

- Fájl: `dist/robot.exe`
- Méret: **46 679 228 bájt**
- SHA-256: `B827594C7C843F2256C7EF54D8F237FB76631A46F8006DCF3CEAED79B4C7FE9B`

A kiadási mappába másolt EXE-n mind a 15 integrációs esetet és a Windows GUI
indítási/bezárási ellenőrzését ismét lefuttattuk; minden ellenőrzés sikeres.
Új build készítésekor a hash megváltozhat; a jegyzőkönyv az itt rögzített példányra vonatkozik.

A `dusza-release` önálló Git-repó. A források, tesztek és dokumentáció mellett
a `dist/robot.exe` és a `dist/project.zip` is verziókövetett. A virtuális környezet,
gyorsítótárak, ideiglenes munkafájlok és futási naplók nem részei a kiadásnak.
Az `ai.md` nyilatkozat tartalma megegyezik a fejlesztői példányéval.

## Képernyőképek és használhatóság

Megtekintett képek: 1440×900, 1920×1080 és 1080×720 szerkesztőnézet,
valamint 1440×900 nyomkövetési és befejezett állapot. A feliratok olvashatók,
a szenzor és aranyszámláló a modellből frissül. A blokknézet hosszú programnál
görgethető; kis ablakban a szimulátor alsó vezérlőihez is görgetni kell.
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
5. A szöveges forrás írásvédett, a szerkesztés a PDF által kért blokkos módon történik.
   Drag-and-drop nincs; a menük és beszúrási pozíciók biztosítják az összes kért műveletet.
6. A felület Windows asztali méretekre készült. Más OS-en, nagyobb DPI-skálázásokon,
   illetve más Python/Qt-verziókkal nem történt teljes ellenőrzés.

A végleges tesztkészletben nincs ismert bukó teszt vagy igazolt nyelvi eltérés.
A PDF-ben talált értelmezési bizonytalanságokat a [requirements.md](requirements.md)
rögzíti; ez nem állítja, hogy a szervezők minden ilyen esetben ugyanezt az értelmezést választják.
