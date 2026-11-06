# Felületi döntések

A felület a szerkesztett MineScript-programot és a robot aktuális állapotát mutatja
egymás mellett. A bal oldalon a szerkeszthető kód, a jobb oldalon a térkép,
a szenzor és a kézi vezérlés látható. Alul a konzol, a napló és a változók segítik
a futás követését. A panelek mérete a köztük lévő fogantyúkkal állítható.

## Megjelenés

- Natív PySide6-widgetek; a térképet a QPainter rajzolja a robotmodell adataiból.
- Segoe UI feliratok és Consolas kódnézet, a Windows rendszerfontjaival.
- Sötét, semleges hátterek. A borostyánszín az aranyat és a vezérlőszavakat emeli ki.
- A nyíl jelzi a robot irányát, a rombusz az aranyat, a téglalap a falat.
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

Az alapértelmezett Kód fülön közvetlenül lehet gépelni. Tab/Shift+Tab, automatikus
behúzás, soronkénti hibajelzés és közös visszavonás segíti a két szerkesztési módot.
A félkész szöveg menthető; hibás forrás esetén a futtatás és a blokkszerkesztés tiltott.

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
fontjait. A végső felület egyszerűbb a korábbinál; a blokkos mód szándékosan másodlagos,
és kis ablakban sűrűbb. Ez használhatósági kompromisszum, nem elhagyott szerkesztési művelet.

A dokumentációban megőrzött képernyőkép: [nyomkövetés](images/nyomkovetes.png).
A részletes teszteredményeket az [ellenőrzési jegyzőkönyv](verification.md) tartalmazza.
