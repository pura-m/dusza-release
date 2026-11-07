# A design.md natív megvalósítása

Az áttervezés alapja a csapat által megadott [design.md](../design.md).
A kiadás PySide6-widgeteket és QPainter-rajzolást használ. A MineScript interpreter,
a robotmodell és a futásvezérlés forrása az áttervezés során nem változott.

## Elrendezés és tipográfia

A fekete munkafelületen balra a robotprogram, jobbra a térkép, alatta a kézi
vezérlés és a Változók / Konzol / Napló fülek láthatók. A felső MINE // SCRIPT
felirat vékony és vastag szedést párosít. Az üvegpanelek finom fényes pereme
jelzi a csoportokat; a gombok és mezők szögletesek. A főablak margója vízszintesen
3,5%, függőlegesen 3%, használható minimális térközzel. A fejléc fölött külön
hely marad a Panelek gombnak. A hosszú fájlnév teljes alakja eszköztippben olvasható.
A felső fejlécnek és a Panelek gomb alapállapotának nincs háttérkitöltése,
elmosása vagy kerete; a fejléc továbbra is mozgatható és méretezhető.

A feliratok helyi Montserrat betűkészlettel jelennek meg, 300–800 közötti
vastagságokkal. A kód és a napló fehér, Consolas betűkkel. A program nem tölt
le betűt indításkor. A TTF a [Google Fonts hivatalos gyűjteményéből](https://github.com/google/fonts/tree/main/ofl/montserrat)
származik; az OFL-licenc a fájl mellett van. A natív Qt miatt a tervben szereplő
WOFF2 helyett ugyanennek a családnak a TTF-változata került a csomagba.

A Blokkok az elsődleges szerkesztő, a Kód szabadon választható. A blokkfa alatti
ismételt forrásnézet megszűnt, így több sor marad a blokkoknak. A felső sorban
az Új blokk és a beszúrás helye maradt; módosítás dupla kattintással vagy Enterrel,
törlés Delete-tel és a helyi menüből érhető el. A visszavonás/újraalkalmazás a
szerkesztő … menüjében és a korábbi gyorsbillentyűkkel működik.
A nyomkövetés a blokkfában is kiemeli az aktuális sort, az else sort külön kezeli.
A futtatás, nyomkövetés,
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

## Felül középen megjelenő értesítések

A referencia ikon–szöveg felépítése a `design.md` 7.17. pontjának natív változatát
kapta: szögletes, áttetsző sötét blokk, bal oldali akcentusvonal, Montserrat cím
és leírás, alul zsugorodó lejárati jelző. Az ikon és a cím különbözteti meg az
információt, sikert, figyelmeztetést, hibát és rendszerüzenetet. Minden típus a
felhasználó közös akcentusát használja; nincs külön típusszín, szivárvány vagy glow.
A pozíció a csapat kérésére felül középen, a fejléc alatti sávban van, és független
a mozgatható panelek helyétől. Az értesítések nem kapnak háttérelmosást.

Mentés és megnyitás után, a futás végén, valamint fájl-, interpreter- és kézi
vezérlési hibánál valódi eseményből készül üzenet. A futás összegzésében a sor- és
aranyszám ugyanabból a modellből származik, mint a többi panel. A gépelés közbeni
szintaktikai hiba továbbra is az editorban marad, ezért nem keletkezik értesítés
minden félkész szó után. A nem mentett módosításokról továbbra is a megerősítő
párbeszédablak kérdez; egy passzív értesítés nem helyettesít döntést.

Egyszerre legfeljebb három kártya látható; tizenkét további várhat sorban.
Az azonos üzenetek összevonódnak, számlálót kapnak és újraindul a lejáratuk.
A hiba azonnal helyet kap. Az alap időtartam 5, figyelmeztetésnél és hibánál
8 másodperc. A normál belépés 320 ms-os felülről érkezés és áttűnés, a kilépés
160 ms-os áttűnés; csökkentett mozgásnál nincs eltolás, az áttűnés 120 ms.
A hosszú szöveg legfeljebb három sor, szükség esetén három ponttal rövidítve;
a teljes szöveg az akadálymentességi névben is szerepel.

A réteg nem kér fókuszt, az egérkattintások átjutnak rajta, és elrejtett HUD mellett
is jelzi a hibát. Az időzítő csak az értesítések alatt fut, és csak a kártyák
területének újrarajzolását kéri. Bezáráskor leáll. Az interpreter és a naplózási
szabályok nem változtak. A meglévő True-black flat irányt tartottuk meg; a vizuális
ellenőrzés a tényleges Qt-képeken a középre igazítást, a magyar ékezeteket és a
hosszú fájlutak tördelését vizsgálta. Képek:
[mentés laptopon](images/ertesites.png), [több értesítés](images/ertesitesek.png).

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
a natív rajzoló ezt helyezi a jobb alsó sarokba. A legutóbbi játékbeli referencia
alapján a fej balra nyúlik, a nyél ferdén lefelé fut, a fogás az alsó képszélen kívül
marad. A kép matt megvilágítást és éles textúramintavételt használ; külön rajzolt
alkar vagy kesztyű nincs a látómezőben. Az elhelyezés a magassággal arányos,
széles képernyőn is a jobb szélhez kötött.
A korrigált tartás valódi perspektivikus renderből készül: a kamera helyi
függőleges tengelye körüli 55°-os elfordítás külön beállítás a képsíkbeli dőléstől.
Az oldallapok láthatók, a közelebbi és távolabbi részek mérete eltér.
A [modell forrása és licence](assets.md) a kiadás része.
A terv FiveM-specifikus emblémái és szövegei helyett a MineScript címe,
valós programadatai és a csapat robotikonja szerepelnek.

## Áttetsző üvegfelületek

A szerkesztő, a térkép és a futási panel az aktuális bányaképből vesz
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
A visszaállítás az aktuális ablakhoz számított alapelrendezést hozza vissza.

## Ablakméret és kijelzőméretezés

A későbbi kérés alapján az alapelrendezés arányai az ablakot követik; a korábbi
760/440/320 pixeles panelplafonok megszűntek. A szerkesztő játékban a használható
szélesség 56%-át kapja, a futási panel 31%-át, a térkép 24%-át. A minimális
tartalomméret és a panelközök korlátozzák ezeket, hogy laptopon se fedjék egymást.
Szerkesztőnézetben a két oszlop kitölti a rendelkezésre álló területet.

A betűk, gombok, térközök, táblázatsorok és fogantyúk közös léptéke a logikai
ablakméretből készül: `max(1, min(2.5, szélesség/1440, magasság/900))`, 0,05-ös
lépésekre kerekítve. A Windows DPI-szorzóját nem alkalmazzuk másodszor.
Egy 3840×2160-as, 100%-os nézet 2,4-szeres felületet kap; 200%-os DPI mellett
ugyanazon fizikai méreten a Qt 1920×1080-as logikai területén 1,2-szeres skála működik.
A szöveg így mindkét esetben hasonló fizikai méretben jelenik meg.

Az egyénileg mentett panelarányok megmaradnak. A kis ablakhoz igazítás nem írja
felül őket, visszanagyításkor helyreállnak. A főablak induláskor a kijelző
használható területének 92%-os szélességét és 90%-os magasságát veszi fel,
960×540-es logikai minimummal. A csökkentett mozgás és a kamera FOV-ja változatlan.

Ellenőrzés: kilenc logikai ablakméret 960×540-től 3840×2160-ig, továbbá
1280×720 és 1920×1080 méret 150% és 200% DPI mellett. A tényleges Qt-képek és
geometriák a `tools/capture_responsive.py` segéddel újra előállíthatók.
Technikai forrás: [Qt High DPI](https://doc.qt.io/qt-6/highdpi.html).

Technikai források: [Qt QMouseEvent](https://doc.qt.io/qtforpython-6/PySide6/QtGui/QMouseEvent.html),
[Qt QSettings](https://doc.qt.io/qtforpython-6/PySide6/QtCore/QSettings.html).
Példa: [egyéni elrendezés](images/egyeni_elrendezes.png).

## Végleges csákánypóz

A csapat beállítása a kiadás része: x=100%, y=38,5%, méret=100%, oldalfordítás
68,7°, billentés 37,5°, dőlés −7,1°. A képet ugyanazzal a natív renderelővel
rögzítettük, amely a beállítóban megjelent. A játék a kész PNG-t használja,
az ablak arányaihoz igazított elhelyezéssel. A kézi beállító felülete, menüpontjai
és indítója eltűnt; a fejlesztési rendersegéd csak a végleges asset újrakészítésére szolgál.
A rögzítés előtt és után öt képméreten, három FOV mellett a játékbeli kép
képpontról képpontra azonos. Kép: [csákány](images/csakany.png).

## Képernyőképes ellenőrzés és javítások

A kibővített súgó ugyanazon ablakban tartalmazza a használatot és a szintaxist,
26 témával és 15 másolható programmal. Az F1 az első lépésekre visz, az F2 és a
fejléc Súgó gombja megőrzi az aktuális keresést és témát. A témakörválasztó és a
keresés együtt működik; a címegyezések megelőzik a törzsszöveg találatait.
A lista és a leírás kis ablakban külön görgethető. A belső hivatkozások nem nyitnak böngészőt.

A blokkablak fő kérdése: milyen utasítást állítok össze, és milyen érték kerül bele?
A lenyílókban szám, logikai érték és programbeli név választható; a szenzor és
fordulás gyakori értékei magyarázatot kapnak. A kódba csak a MineScript-token kerül.
A saját nevek bevitele megmarad. Látható nyíl és nagyobb listasor segíti az egérhasználatot;
a súgógomb a kiválasztott utasításra vagy műveletre vezet. A meglévő Montserrat,
fekete felületek és választott akcentus változatlanok. A natív ablakok ellenőrzése
valódi Qt-képekkel és eseményekkel történt, böngészős inspector helyett.
Képek: [közös súgó](images/sugo.png), [blokkparaméterek](images/blokk_valasztok.png).

A tervezési készség iránya True-black flat, kezdőértéke 421685703. A csapat
terve elsőbbséget kapott a készség általános szabályaival szemben, így a választott
szín a gombokon is megjelenik, és a lebegő panelek árnyékot kaphatnak.

| Terület | Korábbi felület | Áttervezett felület |
| --- | --- | --- |
| Tipográfia | Segoe UI, sárga kódkulcsszavak | Helyi Montserrat, fehér kód |
| Navigáció | Menüsor és eszköztár | Közös fejléc, szerkesztő alatti futásvezérlés |
| Panelek | Osztott keretes munkaterület | 3 üvegpanel finom peremmel, háttér nélküli fejléc, felül középre horgonyzott értesítések |
| Játéknézet | Külön elrendezésbe áthelyezett widgetek | Azonos szülőn maradó panelek, csak geometriai váltás |
| Napló | Külső program is megnyílhatott | Belső Napló fül és másolás |
| Személyre szabás | Rögzített téma | 9 szín, saját hexérték, tárolás, csökkentett kameramozgás |
| Méretek | Rögzített panelplafonok, 1000×680-as minimum | Arányos panelek és felületi lépték, 960×540–3840×2160, 150/200% DPI |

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
widgetgeometriát és Qt-képernyőképeket vizsgáltunk. A DPI-próbák szimuláltak;
fizikai TV-n, eltérő nézési távolságokról külön használhatósági próba még nem történt.

A legutóbbi felülvizsgálat megtartotta a korábbi True-black flat irányt
(421685703), a csapat által kért üveghatással. A képernyő fő kérdése változatlan:
milyen programot építek, és mit csinál most a robot? A blokkfa több helyet kapott,
a szöveg és a blokk ugyanazon program két füle, az aranyszámláló és a napló továbbra
is a közös modellből készül. A szélső képméreteken nincs alapértelmezett panelütközés.
A vizuális ellenőrzés javította a nagyítás után megmaradó régi belső térközöket,
a kis ablakban kétsoros vezérlés minimumszélességét és a QSS által eltakart
blokknyomkövetési sorjelölést. Képek:
[laptop](images/laptop.png), [4K játéknézet](images/tv_4k.png).

Képek: [nyomkövetés](images/nyomkovetes.png), [játéknézet](images/jateknezet.png),
[szintaxissegéd](images/szintaxis.png), [megjelenés](images/megjelenes.png).
A futtatások eredménye: [ellenőrzési jegyzőkönyv](verification.md).

A Megjelenés ablak Grafika listája Normál és Kímélő módot kínál, a meglévő
színválasztó és FOV alatt. A normál képi világ az alapértelmezett; a kímélő mód
kisebb részletességet és ritkább kamerafrissítést ad, az üvegpaneleket megtartja.
A 960×540-es és 1440×900-as munkaterület mindkét módban megtekintett, a beállítóablak
520×507–509-es méretben olvasható. A kimeneti nézetek hozzáfűzése megtartja a
kijelölést és a visszagörgetett pozíciót; a lista végén automatikusan követik a futást.
