# A design.md natív megvalósítása

Az áttervezés alapja a csapat által megadott [design.md](../design.md).
A kiadás PySide6-widgeteket és QPainter-rajzolást használ. A MineScript interpreter,
a robotmodell és a futásvezérlés forrása az áttervezés során nem változott.

## Elrendezés és tipográfia

A fekete munkafelületen balra a robotprogram, jobbra a térkép, alatta a kézi
vezérlés és a Változók / Konzol / Napló fülek láthatók. A felső MINE // SCRIPT
felirat vékony és vastag szedést párosít. Az üvegpanelek finom fényes pereme
jelzi a csoportokat; a gombok és mezők szögletesek. A főablak margója vízszintesen
5%, függőlegesen 6,5%. A hosszú fájlnév teljes alakja eszköztippben olvasható.

A feliratok helyi Montserrat betűkészlettel jelennek meg, 300–800 közötti
vastagságokkal. A kód és a napló fehér, Consolas betűkkel. A program nem tölt
le betűt indításkor. A TTF a [Google Fonts hivatalos gyűjteményéből](https://github.com/google/fonts/tree/main/ofl/montserrat)
származik; az OFL-licenc a fájl mellett van. A natív Qt miatt a tervben szereplő
WOFF2 helyett ugyanennek a családnak a TTF-változata került a csomagba.

A Blokkok az elsődleges szerkesztő, a Kód szabadon választható. A blokkfa alatt
élő szöveges előnézet maradt, a kettő aránya állítható. A futtatás, nyomkövetés,
lépés, szünet, leállítás és alaphelyzet gombja a szerkesztő alján van; keskeny
panelben két sorba rendeződnek. A futási számláló tényleges adatot mutat,
például `64 / 1000`, a vékony folyamatjelző pedig az utasításkeret felhasználását.

A panelekben nincs állandó útmutató. Az F1 használati útmutatója és az F2
kereshető, másolható példákkal ellátott teljes szintaxissegéd továbbra is elérhető.
A Ctrl+L az alkalmazás saját naplófülére vált, külön program indítása nélkül.

## Színek és állapotok

Az alapértelmezett kiemelés fehér. A Megjelenés ablak kilenc előre megadott
színt, hexadecimális bevitelt és Qt-színválasztót kínál. A választás a feliratok,
fülek, nyilak és kiemelések színét módosítja, a kód fehér marad. A csapat eredeti
robotképe változatlan; az arany és a bányavilág megtartja saját színeit.

A sötét szín HSL-világosságát a megjelenítéshez növeljük: az aktív kitöltés
kontrasztja legalább 3:1, a teljes fényerejű feliraté legalább 4,5:1 a #141414
felülethez képest. Az inverz felirat a nagyobb kontrasztú fekete vagy fehér.
A natív változat az APCA helyett WCAG relatív fénysűrűséggel számol; a halvány
másodlagos és letiltott állapotok külön átlátszóságot kapnak. A felhasználó eredeti
hexadecimális választását tároljuk, nem a világosított színt.

A tárolás QSettings-alapú, `MineScript/Native` csoportban. A témaváltás a futó
interpretert, a robotot, a kurzort, a forrást és a naplót változatlanul hagyja.
A hibás sor erősebb kiemelést és szöveges hibajelzést kap; hibás forrás mellett
a futtatás és a blokkszerkesztés továbbra is tiltott.

## Kapcsolható játéknézet

Az alkalmazás játéknézetben indul. Az F9 és a fejléc nézetváltó gombja
a meglévő paneleket rendezi át. A kamera
kitölti a hátteret, a szerkesztő bal alul, a térkép jobb felül, a kézi vezérlés
és a futási fülek jobb alul maradnak. Ugyanazok a widgetek és ugyanaz a robot
szerepelnek mindkét nézetben. A középső terület szabadon hagyja a bányaképet.

A kamera továbbra is a valódi rácstérképet rajzolja; az aranyat a fal eltakarja.
A pixelgrafika legfeljebb 560 pixel széles belső képből készül, a vezérlők teljes
felbontásúak. Sem a rajzolás, sem a nézetváltás nem hajt végre robotutasítást.
A kamerára kattintva a W/A/D/E és a nyilak ugyanazt a kézi API-t hívják, mint
a gombok; kódgépelés közben nem mozgatnak. A kézi művelet megszakítja a programot,
és nem ír új műveletet a naplóba.

Árnyékot csak a játéknézet lebegő panelei kapnak. A későbbi felhasználói kérés
alapján a korábbi sötét felületek áttetsző, finoman elmosott üvegpanelekké váltak.
A kamerafordulás 320 ms-os, a haladás 200 ms-os quintic átmenetet használ,
az elején és a végén nulla sebességgel és gyorsulással. A 16 ms-ra állított
pontos Qt-időzítő valós eltelt időből számol; a tényleges képkockasebesség gépfüggő.
Új cél esetén az aktuális interpolált pózból indul, így a köztes állás nem ugrik vissza.
A Megjelenés ablakban a kameramozgás kikapcsolható; ez nem változtatja meg a futtatás sebességét.
A vízszintes látómező 95°, ugyanitt 70–110° között állítható és automatikusan mentődik.
A falak, arany és padló ugyanazt a vetítést használják. A kézben tartott csákány
képernyőhöz viszonyított mérete nem változik a látómező állításakor.
A csapat archívumából átvett 3D-modellből Blenderrel készült átlátszó PNG;
a natív rajzoló ezt és a robot kesztyűjét helyezi a jobb alsó sarokba.
A [modell forrása és licence](assets.md) a kiadás része.
A terv FiveM-specifikus emblémái és szövegei helyett a MineScript címe,
valós programadatai és a csapat robotikonja szerepelnek.

## Áttetsző üvegfelületek

A fejléc, a szerkesztő, a térkép és a futási panel az aktuális bányaképből vesz
mintát. A háttér 12 logikai pixel sugarú elmosást, áttetsző sötét réteget és
visszafogott, semleges fényes peremet kap. A mezők és a kód sorszámsávja is
áteresztik ezt a hátteret. A betűk, gombok és térképszimbólumok élesek maradnak.
Az eredeti szögletes forma és a felhasználó által választott akcentusszín megmaradt.

A natív felület `QGraphicsBlurEffect` segítségével, külön képen szűri a kamera
eredményét; CSS `backdrop-filter` nem kerül a Qt-stíluslapba. A mintavétel a
játékvilágot tartalmazza, más panelek szövegét nem. A panel mozgatása csak a
kivágást változtatja. A közös elmosott kép a kamerakép vagy a méretezési arány
változásakor készül újra; elrejtett panelekhez nem számolunk elmosást.
Szerkesztőnézetben ugyanez az üvegfelület a semleges háttér fölött látható.

A szűrés előtt a képszélek ismétlésével kibővített képet készítünk, így nem kerül
fekete vagy átlátszó perem a látható képbe. Az új megjelenítés nem olvassa ki
újra az utasításokat és nem módosítja a robotot, a felfedezettséget vagy a naplót.
A képernyőképes ellenőrzés a fehér és a lila témára, a kis és normál ablakra,
valamint az egyéni elrendezésre is kiterjedt.

Technikai forrás: [Qt QGraphicsBlurEffect](https://doc.qt.io/qtforpython-6/PySide6/QtWidgets/QGraphicsBlurEffect.html).

## Személyre szabható elrendezés

A fejléc, a robotprogram, a térkép és a futási adatok panelje mozgatható,
méretezhető és külön elrejthető. A cím a mozgatófogantyú; a jobb alsó sarok
két átlós vonala méretezést jelez. A szerkesztő belső felülete továbbra is
szövegkijelölésre, blokképítésre és görgetésre szolgál, nem indít panelhúzást.
Az egérglobális koordinátáiból számított elmozdulás elkerüli a húzott widget
saját koordinátáinak változásából eredő ugrálást.

A Panelek menü a jobb felső sarokban mindig elérhető, F4-gyel is megnyitható.
Visszahozza az egyenként elrejtett elemeket, és visszaállítja az aktuális nézet
elrendezését. F11 ideiglenesen elrejti vagy visszahozza a felületet; a mentett
egyéni láthatóság megmarad. A kódfókusz és a naplómegnyitás az elrejtett panelt
is előhozza. A futás, a robot, a napló és a szerkesztett program nem változik.

A QSettings-be az ablakhoz viszonyított arányok kerülnek, külön a két nézethez.
Átméretezéskor a panelek az ablakon belül maradnak, használható minimumot kapnak;
a kisebb ablak átmeneti korrekciója nem írja felül a nagyobbhoz mentett arányokat.
Az egyéni elrendezésben az átfedés megengedett, a címre kattintott panel előrekerül.
A visszaállítás újra a design.md eredeti margóit és pozícióit használja.

Technikai források: [Qt QMouseEvent](https://doc.qt.io/qtforpython-6/PySide6/QtGui/QMouseEvent.html),
[Qt QSettings](https://doc.qt.io/qtforpython-6/PySide6/QtCore/QSettings.html).
Példa: [egyéni elrendezés](images/egyeni_elrendezes.png).

## Képernyőképes ellenőrzés és javítások

A tervezési készség iránya True-black flat, kezdőértéke 421685703. A csapat
terve elsőbbséget kapott a készség általános szabályaival szemben, így a választott
szín a gombokon is megjelenik, és a lebegő panelek árnyékot kaphatnak.

| Terület | Korábbi felület | Áttervezett felület |
| --- | --- | --- |
| Tipográfia | Segoe UI, sárga kódkulcsszavak | Helyi Montserrat, fehér kód |
| Navigáció | Menüsor és eszköztár | Közös fejléc, szerkesztő alatti futásvezérlés |
| Panelek | Osztott keretes munkaterület | 3 fő panel és fejléc, áttetsző üvegfelület és finom perem |
| Játéknézet | Külön elrendezésbe áthelyezett widgetek | Azonos szülőn maradó panelek, csak geometriai váltás |
| Napló | Külső program is megnyílhatott | Belső Napló fül és másolás |
| Személyre szabás | Rögzített téma | 9 szín, saját hexérték, tárolás, csökkentett kameramozgás |
| Méretek | 1000×680–1920×1080 | 1000×680, 1440×900, 1920×1080, 3440×1440 |

Valódi Qt-képernyőképek készültek a két nézetről, mindkét szerkesztési módban,
valamint hibás és üres programról, nyomkövetésről, befejezett futásról, súgóról
és beállításokról. A felülvizsgálat után javult a kis térkép számozása, eltűnt
a túl vastag osztóvonal és az üres hibahely a blokkablakból. A 700×460-as
szintaxissegéd témái és szövege külön görgethető. A legkisebb játéknézetben
a blokkfa kevesebb sort mutat; a szerkesztéshez teljes magasságú nézet választható.

Az ellenőrzés `tools/capture_design.py` és `tests/test_design.py` segítségével
megismételhető. A teszt méri a panelek ütközésmentességét, a vezérlők elérhetőségét,
a színkontrasztot, a magyar betűk meglétét és az állapot megőrzését. DOM és
böngészős inspector nem alkalmazható erre a natív Qt-felületre; helyette tényleges
widgetgeometriát és Qt-képernyőképeket vizsgáltunk. Nagy DPI-skálázáson külön
használhatósági ellenőrzés még szükséges.

Képek: [nyomkövetés](images/nyomkovetes.png), [játéknézet](images/jateknezet.png),
[szintaxissegéd](images/szintaxis.png), [megjelenés](images/megjelenes.png).
A futtatások eredménye: [ellenőrzési jegyzőkönyv](verification.md).
