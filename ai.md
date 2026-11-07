# Mesterséges intelligencia használata

## Eszközök és azonosítók

- **OpenAI Codex**: a projektet a helyi fájlrendszerben szerkesztő fejlesztői ügynök.
- **Modell: GPT 6 Astra**, **Extra High** beállítással. Ezt a felületen látható
  megnevezést a csapat 2026. november 7-én megerősítette. Külön, dátummal jelölt
  modell-snapshot nem áll rendelkezésre; ilyen azonosítót nem találunk ki.
- **Helyben ellenőrzött eszközverziók:** a PATH-on elérhető Codex CLI
  `0.164.0-alpha.11.1` (`codex --version`), az azt tartalmazó VS Code Codex-bővítmény
  `26.1021.22027` (a telepített csomag `package.json` állománya szerint).
- Alkalmazott helyi készség: `design-taste-frontend` (tasteskill v2), az
  alkalmazásképernyőkre vonatkozó rész. A kiválasztott stílus neve: `True-black flat`;
  a legutóbbi áttervezés véletlenszám-generátorának kezdőértéke: 421685703.
  A csapat által megadott `design.md` előírásai elsőbbséget kaptak a készség
  általános stílusajánlásaival szemben. A felület natív Qt-megvalósítás,
  saját rajzolt térképpel.

## Felhasználás és arány

A mesterséges intelligencia (MI) feldolgozta a 19 oldalas feladatot és annak blokkábráit,
megtervezte és megírta az értelmezőt, a szerkesztőmodellt, a PySide6 grafikus felületet,
az automatizált teszteket, az összeállítási és csomagolási segédprogramokat, valamint a dokumentációt.
A most létrehozott projektkód becsült, MI-vel előállított aránya **közel 100%**;
ez nem tartalmazza a Python, Qt és egyéb külső könyvtárak kódját.
Az egyedi robotikont a csapat adta meg `RobotNbg.png` néven; az MI a képfájl
módosítása nélkül illesztette a térképes megjelenítésbe.

Az utólagos felületegyszerűsítés és a szöveges szerkesztő is MI segítségével készült.
A kötelező blokkos mód megmaradt; az új szöveges szerkesztést, közös visszavonást,
félkész program mentését és a hibás kód futtatásának tiltását külön Qt-tesztek ellenőrzik.
Az MI készítette a kapcsolható belső nézetet, a programmal előállított grafikát és a hozzá
tartozó teszteket is. Külön ellenőrzés igazolja a fal mögötti arany takarását,
a rajzolás mellékhatásmentességét, a nézetváltás állapotmegőrzését és a naplóegyezést.
Az MI állította vissza elsődlegesnek a blokkos szerkesztőt, a választható szöveges
mód megtartásával; a kereshető szintaxissegéd szövegét, másolható mintáit és tesztjeit
is elkészítette.

A 2026. november 7-i natív áttervezés szintén MI segítségével készült: az MI
a csapat által átadott `design.md` alapján átírta a panelek elrendezését,
a stíluslapot és a párbeszédablakokat, színválasztást és csökkentett kameramozgást
adott hozzá. A Montserrat külső, OFL-licencű betűkészlet, nem MI-vel előállított
grafika. A robotkép és az interpreter forrása ebben az áttervezésben nem változott.
A követelményekhez kapcsolódó működést és az új felületi állapotokat tesztek,
valódi Qt-képernyőképek és a csomagolt Windows-alkalmazás ellenőrzése fedik le.

Az MI készítette a később kért, alapértelmezett játéknézetet és a mozgatható,
méretezhető, elrejthető paneleket is. A nézetenkénti elrendezésmentést, az elrejtett
vezérlők visszahozását, a kis ablakhoz igazítást és a futás változatlanságát
valódi Qt-egéreseményekkel tesztelte. A `build.md` és ez a nyilatkozat magyar nyelvű.

Az utólag kért, „liquid glass” jellegű áttetsző panelek és a natív háttérelmosás
is MI segítségével készült. A megoldás a meglévő kameraképet használja, közös
gyorsítótárral; új képi asset nem készült. Külön tesztek ellenőrzik az elmosást,
a kép szélének megőrzését, a panelpozíciónak megfelelő mintavételt, a gyorsítótárat
és a futó program változatlan állapotát.

A gyémántcsákányt a csapat `minecraft_diamond-pickaxe.zip` archívumként adta meg.
Ez Blender3D külső, CC BY 4.0 licencű modellje, nem MI-vel generált grafika.
Az MI készítette a Blender-renderelés segédprogramját, beállította a kamerát és
a világítást, majd a modellből kapott átlátszó PNG-t robotkézzel illesztette a
natív nézetbe. Az eredeti modell, textúra és licenc változatlanul szerepel a csomagban;
a [forrásjegyzék](docs/assets.md) rögzíti a készítőt és a felhasználást.
Az MI készítette a finomabb kamerafordulást, a nagyobb és állítható látómezőt,
valamint a folytonosságot, szöghatárt, vetítést és állapotmegőrzést ellenőrző teszteket.

Az MI készítette az ablakméretet követő panelek és a felületi lépték módosításait,
valamint a blokkszerkesztő egyszerűsítését is. A megismételt forrásnézet helyett
a Kód fül maradt, a blokkfában közvetlen futássor-kiemelés készült. A helyi menüt,
Enter/Delete billentyűket, visszavonást és az átméretezés állapotmegőrzését
Qt-tesztek ellenőrzik. A megjelenítési próbák kilenc ablakméretet és külön
folyamatokban 150/200%-os DPI-szimulációt tartalmaznak; fizikai TV-próba nem történt.

Az MI a felhasználó értesítési referenciája és a `design.md` 7.17. pontja alapján
elkészítette a felül középre horgonyzott natív értesítéseket, valamint eltávolította
a fejléc háttérrajzolását. A szögletes kártyák a választott akcentust követik;
az ikonokat QPainter rajzolja. A megvalósítás deduplikálást, korlátos várólistát,
lejárati jelzőt és a csökkentett mozgás beállítását is kezeli. A tesztek tényleges
mentést, futásvéget, hibát, kattintás-áteresztést és háttér nélküli fejlécet vizsgálnak.

Az MI készítette a kézi csákánybeállítót is: az egérrel mozgatható és térben
forgatható előnézetet, a méret- és szögmezőket, a mentést/visszavonást, a JSON
profilok importálását és exportálását, valamint a `pickaxe_tool.bat` indítót.
Az egyéni szögekhez natív Python/QPainter renderelő készült a meglévő külső
modellből; új MI-generált képi asset nincs. Qt-tesztek ellenőrzik a valódi
egéreseményeket, az újraindítás utáni beállításokat és a robotprogram változatlanságát.

A csapat végleges kézi beállítása után az MI eltávolította a beállítót és
indítóját, a kiválasztott pózt pedig rögzített PNG-ként építette a játékba.
A natív renderelő fejlesztési segéddé vált; a futó alkalmazás csak a kész képet
használja. A régi és új megjelenítés egyezését 15 teljes kameraképen ellenőrizte.

## Ellenőrzés

A teljes PDF-felülvizsgálat a 19 oldal szövegét és a blokkábrákat, valamint a csapat
által továbbított szervezői pontosításokat használta. Az MI külön, valódi Qt-blokkablakokon
keresztül ellenőrizte a bemutató 8.1–8.4. lépéseit. A 240 fájlos helyi csomagpróba
pontos kimeneteket adott; a 35 saját, EXE-be csomagolt Python-modul fordított kódja
egyezett a jelenlegi forrással. A vizsgálat nem helyettesíti a később kiosztott
hivatalos bemeneteket vagy a csapat bemutatóvideóját. Részletek: `docs/pdf-audit.md`.

Az MI stabilitási vizsgálata szimulált írási és lezárási hibával két hibás naplókezelési
ágat reprodukált. A javítás után ezek leállítják a futást, nem jelentenek sikeres
befejezést, és a következő futás ismét indítható. Az MI ideiglenes fájlon át történő
programmentést, csak az új sorokat hozzáfűző konzol- és naplónézetet, valamint csak a
megváltozott cellákat frissítő változótáblát készített. A Megjelenés ablakban választható
Kímélő mód csökkenti a kamerakép részletességét és frissítési gyakoriságát; a Normál
mód az alapértelmezett. A regressziós tesztek fájlhibákat, állapotmegőrzést, kijelölést,
görgetést és beállításmentést vizsgálnak. A helyi mérések nem általános FPS-garanciák.

A csapat által továbbított szervezői pontosítás alapján az MI javította a megszakított
futás naplózását: félbehagyott nyomkövetés után nem kerül EOR a fájlba.
A soronkénti azonnali fájlírás és az új futáskor történő felülírás már működött.
Az MI a tényleges output fájl olvasásával ellenőrző teszteket bővítette az első lépés
előtti és közbeni megszakítással, bezárással, bemenetváltással, alaphelyzettel,
újraindítással és időzített szünet/folytatással. A súgó és a követelményjegyzék is frissült.

Az MI a PDF 8–10. és 18. oldala alapján listából választható blokkparamétereket
készített. A listák számokat, logikai értékeket és a teljes programból összegyűjtött
neveket kínálnak, miközben a szabad bevitel és a futásidejű típusellenőrzés megmarad.
Az MI egyesítette és 26 témára bővítette az útmutatót és a szintaxissegédet,
témaszűrést és a blokkablakból nyitható magyarázatot adott hozzá. A bemutatóprogramot
Qt-párbeszédablakokkal, csak négy új név begépelésével építette fel, majd ellenőrizte
a kódot és a futás eredményét. A meglévő natív stílus és a csákánypóz megmaradt.

A csapat újabb Minecraft-képernyőképe alapján az MI módosította a Blender-render
kameráját, megvilágítását, matt anyagbeállítását és textúramintavételét, valamint
a csákány képernyőbeli elhelyezését. A referencia szerint a fej balra nyúlik,
a markolat a képszél alá kerül, és a külön rajzolt alkar/kesztyű eltűnt.
Az eredeti modell és textúra változatlan maradt.
Az oldalfordításról kapott visszajelzés után az MI az ortografikus renderkamerát
perspektivikusra cserélte, és külön tengelyen állította be a térbeli elfordítást.
A nézetet több kamerabeállítással, majd a tényleges játékban is ellenőrizte.

A nyelvi viselkedést a PDF alapján, előre rögzített elvárt naplókkal teszteltük.
A hivatalos 11–12. oldali példa teljes naplójára pontos szövegegyezés a feltétel.
A grafikus felületet valódi Qt-felületelemekkel teszteltük; a forrásnézet, a mentés, a kézi vezérlés és
az időzített futás közös állapotát integrációs tesztek ellenőrzik. A képernyőképeket
az MI ténylegesen megtekintette, majd javította a látható hibákat. A lefuttatott
ellenőrzések bizonyítékait a `docs/verification.md` tartalmazza.

Az MI által írt teszt önmagában nem független bizonyíték minden lehetséges bemenetre.
A csapat saját ellenőrzésének tényleges résztvevői és módszerei a beadás előtt
rögzítendők: `________________________________________________`.

## Öt tényleges használati eset

1. **Követelmények értelmezése.** Az MI észrevette, hogy a PDF 4. oldalának else-behúzási
   mondata ellentmond a példáknak és a 10. oldalnak. Az utóbbiakat követő döntést
   dokumentálta, és külön tesztet írt az egymásba ágyazott else-ágak társítására.
2. **Típus- és hibaprioritás-kezelés.** Az MI külön ellenőrzést írt a Pythonban
   egészszámtípusból származtatott logikai típus (`bool`) kizárására az egész operandust igénylő műveletekből, valamint az első operandus azonnali
   típusellenőrzésére. A `false and missing` esetet is tesztelte a rövidzár tiltása miatt.
3. **Nem lineáris blokképítés.** Az MI automatizáltan végigépítette a PDF 3.1–3.9.
   szerkesztési lépéseit, a `while megy` blokkal kezdve. A végső forrást a PDF
   bemutatóprogramjával pontosan összehasonlította.
4. **Hibás felületi megjelenítés javítása.** Az első, ablak nélküli megjelenítéssel készített Qt-képernyőképeken
   minden betű négyzetként látszott. Az MI megállapította, hogy a platformnak nincs
   betöltött betűcsaládja, majd a teszt- és képernyőképsegédben betöltötte a Windows betűkészleteit;
   külön javította az öröklődő háttérstílust és a kisebb ablakban fedésbe kerülő elemeket.
5. **Blokkmezők ellenőrzésének szigorítása.** A felülvizsgálat kimutatta, hogy a
   teljes utasítás nyelvtani elemzése önmagában túl megengedő lehet egy `simpleval` mezőnél.
   Az MI mezőnként ellenőrizte a nyelvi egységeket, és a hibák visszatérését ellenőrző tesztet adott hozzá, így a
   `1 + 2` vagy egy új sor nem csempészhető egyszerűérték-mezőbe.

Más MI-eszköz használata vagy emberi felülvizsgálat e dokumentumban nincs
megtörténtként feltüntetve. Ha a csapat később ilyet végez, a tényleges adatokat ide
vezesse fel: `________________________________________________`.
