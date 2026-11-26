# Ellenőrzési jegyzőkönyv

Dátum: **2026. november 8.** Környezet: Windows 11 x64, CPython 3.12.10,
PySide6 6.12.0, pytest 9.2.0, PyInstaller 6.22.3.

## Ténylegesen lefuttatott ellenőrzések

| Ellenőrzés | Eredmény |
| --- | --- |
| `python -m pytest -q` a forrásmappában | **363 passed in 71.07s**, nincs kihagyott vagy sikertelen teszt; november 8-i ismétlés |
| `build.bat` teljes telepítés/teszt/build folyamata | Az isThere-javítás után 363 sikeres teszttel újraépített Windows EXE |
| `isThere` Kód módban | Karakterenkénti gépelés megőrzi a szöveget, fókuszt és kurzort; hiányzó paraméterre és hibás kis-/nagybetűre célzott jelzés; a kész sor blokkmódban is szenzor, futtatva pontos napló és logikai érték |
| `tools/check_exe.py` a végleges binárison | **15 sikeres integrációs eset**, teljes naplóegyezés, 0 kilépési kód, üres stdout/stderr |
| Önálló EXE a forrásfától elkülönítve | Az EXE-t ideiglenes mappába másolva, onnan futott mind a 15 eset |
| `tools/check_exe_gui.py` a végleges binárison | Valódi Windows Qt-főablak létrejött, WM_CLOSE után szabályos kilépés **0** kóddal |
| Tömeges futtatás regressziós tesztjei | A teljes pytest-futásban: fájlnevek, számozás, ZIP-gyökér, korábbi ZIP megőrzése hiba esetén |
| Szervezői pontosítás a folyamatos naplózásról | 13 új eset és a kézi vezérlés meglévő próbái: soronként olvasható output, EOR nélküli megszakítás az első lépés előtt és közben, leállítás/alaphelyzet/bemenetváltás/bezárás, új futás felülírása, időzített szünet/folytatás |
| Stabilitás és részleges felületfrissítés | 27 új eset: napló write/flush/close hibák, eredeti hiba megőrzése, helyreállás új futással, EOR-írás hibája, sikertelen programmentés és fájlcsere, kijelölés/görgetés, változócellák, Normál/Kímélő grafika és tárolása |
| Teljes PDF-felülvizsgálat | 19 oldal ellenőrizve; az új Qt-próba a videó 8.1–8.4. ideiglenes módosításait végigfuttatja, majd törlés után visszaállítja az eredeti programot |
| Tömeges helyi csomagpróba | 240 generált bemenet, Python batch mód, 1,678 s; minden output és ZIP-gyökér pontos. 16 ismert válaszú eset ismétlése, nem hivatalos bemenetek |
| Forrás és EXE kódegyezése | Mind a 35 saját beágyazott Python-modul kódja pontosan egyezik a jelenlegi forrásból fordított kóddal |
| `tools/capture_design.py` | **33** tényleges Qt-képernyőkép: 4 méret × 2 nézet × 2 editor, szöveges és blokkos nyomkövetés, kész futás, két súgóméret, blokkablak, megjelenés két színnel, színezett munkafelület, hibás és üres kód, egyéni elrendezés, panelmenü, elrejtett felület, lila üvegpanelek és 70°/110° látómező |
| `tools/capture_responsive.py` | **58** további Qt-képernyőkép: 9 méret × 2 nézet × 2 editor, két párbeszédablak; 150% és 200% DPI mellett további 2 méret × 2 nézet × 2 editor és két-két párbeszédablak |
| Szintaxissegéd példái | Mind a 15 másolható program sikeresen fut; a kiírt értékek egyeznek a magyarázattal |
| Közös súgó és listás blokkmezők | 9 új teszteset: egérrel és ismételten választott szenzorérték, teljes literálkészlet és futási hibák megőrzése, jövőbeli és kis-/nagybetűs nevek, a PDF teljes nem lineáris építése valódi ablakokkal, közös F1/F2, témaszűrés, belső hivatkozás és modális blokkablakból használható súgó |
| `tools/capture_help.py` | 8 tényleges Qt-kép; megtekintett 940×650 és 700×460 súgó, szenzor- és fordulásblokk, valamint a tényleges lenyíló lista |
| Belső nézet szélső térképméretekkel | 1×1 és 15×15 térkép sikeresen kirajzolva; a felfedezettség változatlan |
| PDF bemutatóprogram | 64 feldolgozott sor, 4 arany, konzol `4`, végpozíció (3,9), szenzor fal |
| PDF kézi vezérlés | A controlleren át az összes **8** arany begyűjtve, falnál megáll, kézi műveletek nem bővítik a naplót |
| `project.zip` beadandócsomag | 120 fájl; sikeres CRC- és bájtszintű ellenőrzés, a teljes fejlesztői projekt a `forras/` mappában, az EXE a `bin/` alatt; `build.md`, `ai.md` és rövid README a gyökérben |
| Kibontott beadandó önálló használata | Szóközt tartalmazó ideiglenes útvonalon az EXE és a forrás is pontosan előállította a hivatalos naplópéldát; a forrás `-S` módban, külső Python-csomagok nélkül futott |
| Kibontott forrás újracsomagolása | A mellékelt csomagoló a `bin/robot.exe` használatával azonos fájlneveket és fájltartalmakat állított elő |
| Egyedi robotikon | A csapat PNG-je változatlan bájtokkal szerepel a forrásban és az EXE-ben; normál térképen és minitérképen ellenőrzött megjelenítés |
| Grafika, betűkészlet és stílus az EXE-ben | Mind a 9 mellékelt fájl (csákány, robotkép, Montserrat, licencek és QSS) bájtról bájtra egyezik a forrással; nincs WebEngine/Chromium a binárisban |
| Színek és beállítások | 13 szín kontrasztja, saját hexérték mentése, hibás bevitel visszautasítása, újranyitás, csökkentett kameramozgás |
| Ablakgeometria | 9 ablakméret × 2 nézet: panelütközés, fejléc, futásvezérlők, sebesség és kézi gombok ellenőrzése |
| Mozgatható panelek | 13 új eset: alapértelmezett játéknézet, valódi egérhúzás és sarokméretezés, mind a 4 panel elrejtése/visszahozása, külön mentett nézetek, újranyitás, visszaállítás, kis ablak, hibás mentett adatok |
| Üvegpanelek | 5 új eset: tényleges elmosás, sötét képszél elkerülése, közös gyorsítótár, pozícióhelyes mintavétel, rejtett panelhez nincs számítás, változatlan interpreter és napló |
| Kamerafordulás és látómező | 8 új eset: finom indulás/megállás, folytonos új cél, ±180° szöghatár, 70°/95°/110° vetítés, üveggyorsítótár frissülése, beállításmentés és hibás mentett értékek kezelése |
| Gyémántcsákány | A felhasználó archívumának négy eredeti fájlja bájtról bájtra egyezik a csomagban szereplőkkel; a csapat végleges pózát tartalmazó 512×512-es átlátszó natív render, kézbeli elhelyezés több ablakméreten ellenőrizve |
| Végleges csákánypóz | A mentett profilból rögzített asset pontosan egyezik a korábbi képpel; 5 képméret × 3 FOV, összesen **15 teljes kamerakép képpontról képpontra azonos** a beállító eltávolítása előtt és után |
| Egyszerűsített blokkszerkesztő és méretezés | 8 új eset: 4 méretben paneleken belüli vezérlők, teljes átméretezési ciklus futó interpreterrel, valódi Enteres blokkablak, Delete/részfatörlés/visszavonás, else-sor kiemelése és ismételt fa-újraépítés |
| Értesítések és háttér nélküli fejléc | 10 új eset: mentés, futásvég, kézi figyelmeztetés, ismétlésszámláló, korlátos várólista, hiba prioritása, lejárat, leálló időzítő, 5 méretben középre igazítás és hosszú szöveg, kattintás/fókusz átengedése, akcentus és csökkentett mozgás; a fejléc képpontjai egyeznek a mögötte lévő kameraképpel |
| `tools/capture_notifications.py` | **27** tényleges Qt-kép: 100/150/200% DPI-n 5 ablakméretben mentés, továbbá több üzenet, lila akcentus, hosszú hiba és elrejtett HUD |

A GUI-indítási ellenőrzés külön, nem látható Windows-asztalt hozott létre;
nem nyúlt a felhasználó meglévő ablakaihoz. A Qt-widget tesztek és a képernyőképek
offscreen platformon futottak, helyi Montserrat és explicit betöltött rendszerfontokkal.
A GUI-tesztek saját ideiglenes QSettings-fájlt használtak; a felhasználó mentett
elrendezését nem módosították.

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
- Szervezői pontosítás: félbehagyott nyomkövetés EOR nélkül; első lépés előtti és
  közbeni leállítás, alaphelyzet, bemenetváltás és bezárás; új futás felülírása,
  valódi időzítővel szünet/folytatás. Az ellenőrzés minden lépés után külön olvassa
  az output fájlt, még a futás és a fájl lezárása előtt.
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
- Témaváltás közben megmaradó interpreter, robotállapot, forrás, kurzor és napló.
- Betöltött Montserrat betűcsalád és magyar ékezetes karakterek.
- Az alkalmazáson belüli naplómegnyitás nem indít külső programot.
- A panelek mozgatása, méretezése és elrejtése megtartja a futó interpretert,
  a robotot, a kódot, a kurzort és a naplót.
- A panelmenü elérhető marad teljes elrejtés után; az Esc a kódot,
  a Ctrl+L a naplót is visszahozza. A visszaállítás nem állítja alaphelyzetbe a robotot.
- A kisebb ablakhoz igazítás után visszanagyítva helyreáll a mentett geometria;
  hibás JSON és érvénytelen geometria esetén használható alapelrendezés indul.
- A kamerakép éles határvonala az üvegháttérben lágy átmenetté válik; az egyenletes
  szín a képszéleken is megmarad. A kód és a vezérlők nem részei a szűrt képnek.
- Egy új kameraképhez a három üvegpanel együtt egyetlen elmosást készít. Mozgatás és
  paneltartalom-változás a közös képet használja; kameraforduláskor frissül.
- A 320 ms-os fordulás fokozatosan indul és áll meg. Újabb cél a két kirajzolt
  képkocka közötti aktuális állásból indul; a szöghatárt a rövid íven keresztezi.
- A látómező valóban szélesíti a kirajzolt sugarak szögtartományát, és frissíti az
  üveghátteret. A csúszka billentyűvel is működik; újranyitáskor megmarad az érték,
  miközben a futó interpreter, a robot és a napló változatlan.
- Átméretezés 1440×900-ról 960×540-re, majd 2560×1440, 3440×1440 és 3840×2160
  méretre: az editor és a betűk nőnek, a vezérlők a panelen belül maradnak,
  a kód, kurzor, modell, napló és mentett panelarányok megmaradnak; visszanagyítás/visszakicsinyítés után helyreáll az elrendezés.
- Enter valódi blokkszerkesztő ablakot nyit; a paraméter módosítása frissíti a
  szöveget. Delete teljes részfát töröl, visszavonás helyreállítja azt.
- A blokknyomkövetés az else sort is külön jelöli, nem változtatja meg a szerkesztési
  kijelölést; az ismételt fa-újraépítés nem őriz hivatkozást törölt Qt-elemekre.
  A regressziós teszt a kirajzolt képpontokon is ellenőrzi a kiemelés megjelenését
  és eltűnését, így a QSS nem rejtheti el észrevétlenül az aktuális sor jelölését.

## Végleges bináris

- Fájl: `dist/robot.exe`
- Méret: **47 177 173 bájt**
- SHA-256: `E42C7870A5B025E68C67FAA3F3F780259DD9F05618FBEF083BA3E5163D568605`

A kiadási mappa forrásaiból újraépített EXE-n mind a 15 integrációs esetet és a Windows GUI
indítási/bezárási ellenőrzését ismét lefuttattuk; minden ellenőrzés sikeres.
Új build készítésekor a hash megváltozhat; a jegyzőkönyv az itt rögzített példányra vonatkozik.

A `dusza-release` önálló kiadási Git-repó, gyökerében a beadandó `project.zip` fájllal.
A teljes forrás, tesztek és dokumentáció a ZIP `forras/` mappájában, a kész EXE
a `bin/` mappában van. A virtuális környezet, gyorsítótárak, ideiglenes munkafájlok
és futási naplók nem részei a kiadásnak.
Az `ai.md` nyilatkozat a natív áttervezést, a személyre szabható paneleket,
az üveghatást, a csákány integrálását, a kamera módosításait, a méretezést és a blokkszerkesztő egyszerűsítését is tartalmazza.
A legutóbbi javítás az `isThere` kifejezés felismerésének sorrendjét és a hiányos,
illetve hibásan írt hívás üzenetét pontosítja. A PDF szerinti nyelvtan és a futási
szabályok megmaradtak; az isThere továbbra is a set jobb oldalán áll, kis i-vel és nagy T-vel.
Megszakításkor továbbra sincs EOR; minden sikeres naplósor azonnal kiíródik.

## Helyi teljesítménymérés

A `tools/benchmark_ui.py` 1440×900-as munkaterületen, 15×15-ös teszttérképpel mért
mediánjai (módonként 24 képkocka): Normál kamerarajzolás **26,163 ms**, elmosás
**6,443 ms**; Kímélő kamerarajzolás **16,979 ms**, elmosás **2,587 ms**. Ezen a mintán
a két művelet összege körülbelül **40%-kal kisebb** kímélő módban. A belső képszélesség
560 helyett 360 pixel, az animáció ütemezése 16 helyett 34 ms; a mozgás időtartama nem változik.

A változatlan, 100 változós és 1000 naplósoros felület frissítése 20 ismétlés mediánjában
**0,389 ms** volt; az átvizsgálás korábbi változatán ugyanez a minta **1,723 ms** volt.
A változótábla csak módosult cellákat ír át, a kimeneti dokumentum csak új sorokat kap.
Ezek helyi műveleti idők, nem teljes alkalmazás-FPS és nem más gépekre szóló garanciák.

## Képernyőképek és használhatóság

Rögzített méretek: 960×540, 1000×680, 1280×720, 1366×768, 1440×900, 1920×1080,
2560×1440, 3440×1440 és 3840×2160, szöveges és
blokkos szerkesztővel, normál és játéknézetben. Megtekintettük a kis és normál
ablakokat, az ultraszéles képet, a hibaállapotot, a súgót és a beállításokat.
Külön rögzített a 1440×900 nyomkövetés és befejezett futás, illetve a
1000×680 hibás és üres program. A szenzor és aranyszámláló
a modellből frissül. A kézi vezérlés minden vizsgált méretnél a képernyőn marad.
Hosszú programnál a kód és a blokkfa, kis ablakban a változólista görgethető.
A szintaxissegéd 940×650 és 700×460 méretben ellenőrzött; témalistája és tartalma
görgethető. Képernyőkép: [szintaxissegéd](images/szintaxis.png).
A belső nézet geometriája mind a kilenc méretben ellenőrzött.
A kód bal alul, a térkép jobb felül, a kézi vezérlés és a futási fülek jobb alul
látszanak. A változók mindkét nézet Változók fülén elérhetők.
Hibás kód mellett is elérhető a nézetváltás, a futtatás viszont letiltott.
Az ismételt forrásnézet eltávolítása után a blokkfa a teljes szerkesztőterületet
használja; 960×540-es ablakban is legalább négy blokksor látszik. A Kód fülön
ugyanaz a program szerkeszthető, közös visszavonással.
Tervezési és javítási részletek: [design.md](design.md).

Az alapértelmezett játéknézet 1000×680 és 1440×900 képeit, valamint a tényleges
egérhúzással átrendezett paneleket, a visszahozási menüt és az F11 állapotát
külön megtekintettük. A címsorok és sarokfogantyúk hozzáférhetők; a Panelek gomb
akkor is látható, amikor a fejléc és mindhárom munkapanel rejtett.
Kép: [egyéni elrendezés](images/egyeni_elrendezes.png).

Az üvegfelületeket fehér és lila témával is megtekintettük. A kód és a feliratok
élesek, a mögöttes arany és falak láthatóan elmosódnak. A képszéli teszt először
enyhe sötétedést talált; a szűrés előtti peremismétlés bővítése ezt kijavította.
Az üveghatás bevezetésekor az elmosott kép újraszámításának helyi mediánja
30 mérésből **5,499 ms** volt
1440×900 ablaknál, 560×350 belső képen; a gyorsítótáras lekérés átlaga 200 mérésből
**0,003 ms**. Ez csak az elmosás költsége, nem a teljes renderelési idő vagy FPS.

A gyémántcsákány kézbeli képe a felhasználó új referenciáját követi: jobbról
balra nyúló fej, lefelé futó ferde nyél, képen kívüli fogás. A jobb szár és a nyél
vége a referencia szerint kilóghat a képből. Külön 1366×705-ös kamerakép is készült,
a meglévő 1000×680, 1440×900 és 3440×1440 képekkel együtt.
Az oldalfordítás javítása a renderkamerát is módosítja: perspektivikus nézet,
külön térbeli elfordítás és képsíkbeli dőlés. Az új 1366×705-ös képen a fej és
a nyél oldallapjai is láthatók; az eredeti glTF és textúra változatlan maradt.
A 70°, 95° és 110° látómező képei ugyanazon a helyen készültek: a csákány mérete
állandó, a környezetből fokozatosan több látszik. Kép: [csákány](images/csakany.png).
A Megjelenés ablak csúszkája és a fokérték kontrasztosan olvasható.

A külön DPI-folyamatok 1280×720 és 1920×1080 logikai ablakot rajzoltak 150% és
200% méretezéssel. A mentett PNG-k fizikai mérete minden esetben a logikai méret
és a tényleges Qt-eszközarány szorzata; a belső felületi skála nem kap dupla szorzót.
A kis, Full HD, QHD, ultraszéles és 4K képeket, valamint a nagyított párbeszédablakot
is megtekintettük. A nézési távolságot ezek a próbák nem modellezik.
Példák: [laptop](images/laptop.png), [4K](images/tv_4k.png).

## Ismert korlátok és még szükséges beadási lépések

1. A csapatnak kiadandó hivatalos versenybemenetek nem álltak rendelkezésre.
   Az azokon elért eredmény és a 300 pont nem igazolható előre.
2. A `bemutato.mp4` felvétel még nem készült el. A teljes, pontonkénti felvételi
   ellenőrzőlista elkészült, de nem helyettesíti a tényleges videót és hangalámondást.
3. Nem történt versenybeadás vagy SFTP-feltöltés. A helyi mintakimenetekből készült ZIP
   kizárólag ellenőrzés, nem hivatalos versenyeredmény.
4. A PDF által előírt blokkos mód az alapértelmezett, a szöveges editor a Kód fülön
   választható. A bemutató blokképítését a Blokkok fülön kell elvégezni.
   Drag-and-drop nincs; a menük és beszúrási pozíciók biztosítják a kért műveleteket.
5. A felület Windows asztali méretekre készült, legalább 960×540 logikai pixelre.
   150/200% DPI-szimuláció történt; más OS-en, fizikai TV-n, eltérő nézési távolságból,
   illetve más Python/Qt-verziókkal nem történt teljes ellenőrzés.
6. A játéknézet szoftveresen rajzolt, retro belső nézet. A képsebesség gépfüggő;
   az animáció nem hajt végre utasításokat, és nem módosítja a robotot vagy a napló tartalmát.

A végleges tesztkészletben nincs ismert bukó teszt vagy igazolt nyelvi eltérés.
A teljes PDF-audit és a beadandók állapota: [pdf-audit.md](pdf-audit.md).
A modellmegnevezés és a helyben azonosított eszközverziók az `ai.md` fájlban rögzítve.
A PDF-ben talált értelmezési bizonytalanságokat a [requirements.md](requirements.md)
rögzíti; ez nem állítja, hogy a szervezők minden ilyen esetben ugyanezt az értelmezést választják.
