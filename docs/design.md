# Felületi döntések

A felület a szerkesztett MineScript-programot és a robot aktuális állapotát mutatja
egymás mellett. A bal oldalon a szerkeszthető kód, a jobb oldalon a térkép,
a szenzor és a kézi vezérlés látható. Alul a konzol, a napló és a változók segítik
a futás követését. A panelek mérete a köztük lévő fogantyúkkal állítható.

## Megjelenés

- Natív PySide6-widgetek; a térképet a QPainter rajzolja a robotmodell adataiból.
- Segoe UI feliratok és Consolas kódnézet, a Windows rendszerfontjaival.
- Sötét, semleges hátterek. A borostyánszín az aranyat és a vezérlőszavakat emeli ki.
- A csapat `RobotNbg.png` képe jelöli a robotot, külön sárga nyíllal az irányához.
  Az eredeti, átlátszó PNG változatlanul a `gui/assets/robot.png` fájlba került.
  A kép mindkét térképen állva marad; forduláskor az irányjelző fordul el.
  A rombusz az aranyat, a téglalap a falat jelöli.
- A forrásban külön kiemelés jelzi a következő utasítást és a hibás sort.

A korábbi sötét irány megmaradt (True-black flat, seed 1087760520), új stíluskiosztás
nélkül. Az egyszerűsítés a szerkezetet érinti: elmaradt a külön termékfejléc,
a megismételt naplógomb, az üzenetfül, a nagy számlálók és a fedéskapcsoló.
A térkép továbbra is a valódi állapotot mutatja, a szín az aranyat és a kódot emeli ki.

## Szerkesztés és futtatás

A beágyazott blokkok, az else ág és a paramétermezők a feladat 7–10. oldalán
bemutatott szerkezetet követik. Az értékkifejezés típusa külön menüből választható.
A blokkfa külön Blokkok fülre került, az élő szöveges előnézettel együtt.
Ezt a PDF kötelező funkcióként írja elő, ezért az egyszerűsítés során megmaradt.

Az alapértelmezett Blokkok fül mellett a Kód fülön közvetlenül lehet gépelni. Tab/Shift+Tab, automatikus
behúzás, soronkénti hibajelzés és közös visszavonás segíti a két szerkesztési módot.
A félkész szöveg menthető; hibás forrás esetén a futtatás és a blokkszerkesztés tiltott.
Javítás után ismét használható a blokkos mód. A nyomkövetés a választott nézetben marad.
Az F2-vel megnyitható szintaxissegéd külön, nem modális ablak: írás közben nyitva
tartható, teljes szövegében kereshető, és a példái gombbal másolhatók.

A Futtatás és Léptetés közvetlenül az eszköztárról érhető el. A Léptetés új futást
is tud indítani; az első sor előtti megállás az F6 paranccsal érhető el.
A robot állapota, a változók, a konzol és a napló minden lépés után frissül.
Az üres változótábla és a nulla arany a tényleges kezdeti állapotot jelöli.

## Ellenőrzött ablakméretek

A felületet 1000×680, 1080×720, 1440×900 és 1920×1080 méretben ellenőriztük.
Külön pillanatképek készültek nyomkövetésről, kész futásról, blokkos szerkesztésről,
hibás forrásról és üres programról. A térkép és a kézi gombok a legkisebb méretnél
is együtt látszanak. Hosszú programnál a kód és a blokkfa görgethető; kis ablakban
a változók listája is görgetést igényelhet. A panelek aránya kézzel állítható.

A képernyőképes ellenőrzés után a letiltott Futtatás gomb külön, halvány stílust
kapott, és az alaphelyzetben letiltott Szünet gomb feliratát pontosítottuk.
A kész futás megjelenített eredményei egyeznek a teszttel: konzol/count 4, arany 4/8,
szenzor fal, 64 feldolgozott sor. Az üres képernyőn 0 arany és üres változólista látható.

A natív Qt-felületet Qt-képernyőképeken ellenőriztük; HTML/DOM és mobilböngészős
ellenőrzés nem alkalmazható rá. Az ablak nélküli Qt-tesztek külön betöltik a Windows
fontjait. A blokkos mód az elsődleges szerkesztő; a szöveges mód választható.
Kis ablakban a blokkos felület sűrűbb, ezért a fa és az előnézet közötti arány állítható.

A dokumentációban megőrzött képernyőkép: [nyomkövetés](images/nyomkovetes.png).
A részletes teszteredményeket az [ellenőrzési jegyzőkönyv](verification.md) tartalmazza.

## Kapcsolható játéknézet

A Játéknézet gomb és az F9 ugyanazt a felületet rendezi át: a kód bal alsó,
konzolszerű panelbe kerül, a térkép jobb felül marad, a kézi vezérlés és a futási
panelek jobb alul. A kamera a valódi rácstérképből épít belső nézetet.
Sötét kőfalak, tompa fém, meleg arany és pixelgrafika adják a bánya megjelenését.
A szöveg és a vezérlők a korábbi, teljes felbontású Qt-widgetek maradnak.
Blokkos módban a bal alsó panel magasabb, hogy a blokkfa és az élő forrásnézet
1000×680 méretben is együtt használható legyen; szöveges módban kompakt marad.

A világkép sugarak mentén keresi a falakat; az arany takarását ugyanazok a
faltávolságok határozzák meg. A padló és a mennyezet perspektivikus, a textúrákat
és az arany grafikáját saját rajzolókód készíti. A bányászkar csak vizuális elem.
A rajzolás olvassa a robotot, és semmilyen játékműveletet nem hajt végre.

A nézet 1000×680, 1440×900 és 1920×1080 méretben ellenőrzött; a bal alsó panel
kis ablakban görgethető. A változók dupla címkéjét eltávolítottuk a játéknézetből,
és több helyet kapott a futási panel. Visszaváltáskor a normál panelek és a
változótábla láthatósága is helyreáll. A kódba írt W/A/D/E betűk nem mozgatnak:
a kamera billentyűs vezérlése csak a kamerára kattintás után aktív.

A kamera legfeljebb 560 pixel széles képet skáláz a teljes térbe. Ez szándékos
retro megjelenés és processzorigény-csökkentés; a tényleges képsebesség gépfüggő.
A kötelező blokképítés nagyobb munkaterületéhez bármikor vissza lehet váltani.
Megőrzött képernyőkép: [játéknézet](images/jateknezet.png).
