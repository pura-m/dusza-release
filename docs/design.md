# A design.md natív megvalósítása

Az áttervezés alapja a csapat által megadott [design.md](../design.md).
A kiadás PySide6-widgeteket és QPainter-rajzolást használ. A MineScript interpreter,
a robotmodell és a futásvezérlés forrása az áttervezés során nem változott.

## Elrendezés és tipográfia

A fekete munkafelületen balra a robotprogram, jobbra a térkép, alatta a kézi
vezérlés és a Változók / Konzol / Napló fülek láthatók. A felső MINE // SCRIPT
felirat vékony és vastag szedést párosít. A panelek 3 pixeles függőleges vonala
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

Az F9 és a fejléc Játéknézet gombja a meglévő paneleket rendezi át. A kamera
kitölti a hátteret, a szerkesztő bal alul, a térkép jobb felül, a kézi vezérlés
és a futási fülek jobb alul maradnak. Ugyanazok a widgetek és ugyanaz a robot
szerepelnek mindkét nézetben. A középső terület szabadon hagyja a bányaképet.

A kamera továbbra is a valódi rácstérképet rajzolja; az aranyat a fal eltakarja.
A pixelgrafika legfeljebb 560 pixel széles belső képből készül, a vezérlők teljes
felbontásúak. Sem a rajzolás, sem a nézetváltás nem hajt végre robotutasítást.
A kamerára kattintva a W/A/D/E és a nyilak ugyanazt a kézi API-t hívják, mint
a gombok; kódgépelés közben nem mozgatnak. A kézi művelet megszakítja a programot,
és nem ír új műveletet a naplóba.

Árnyékot csak a játéknézet lebegő panelei kapnak; háttérelmosás nincs.
A kameramozgás ease-out cubic átmenetet használ. A Megjelenés ablakban a
kameramozgás kikapcsolható; ez nem változtatja meg a futtatás sebességét.
A terv FiveM-specifikus emblémái és szövegei helyett a MineScript címe,
valós programadatai és a csapat robotikonja szerepelnek.

## Képernyőképes ellenőrzés és javítások

A tervezési készség iránya True-black flat, kezdőértéke 421685703. A csapat
terve elsőbbséget kapott a készség általános szabályaival szemben, így a választott
szín a gombokon is megjelenik, és a lebegő panelek árnyékot kaphatnak.

| Terület | Korábbi felület | Áttervezett felület |
| --- | --- | --- |
| Tipográfia | Segoe UI, sárga kódkulcsszavak | Helyi Montserrat, fehér kód |
| Navigáció | Menüsor és eszköztár | Közös fejléc, szerkesztő alatti futásvezérlés |
| Panelek | Osztott keretes munkaterület | 3 fő panel, 3 px függőleges csoportjelzés |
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
