# Felületi döntések

A felület a szerkesztett MineScript-programot és a robot aktuális állapotát mutatja
egymás mellett. A bal oldalon a blokkfa és a forrás, a jobb oldalon a térkép,
a szenzor és a kézi vezérlés látható. Alul a konzol, a napló és a változók segítik
a futás követését. A panelek mérete a köztük lévő fogantyúkkal állítható.

## Megjelenés

- Natív PySide6-widgetek; a térképet a QPainter rajzolja a robotmodell adataiból.
- Segoe UI feliratok és Consolas kódnézet, a Windows rendszerfontjaival.
- Sötét, semleges hátterek. A borostyánszín az aranyat és a vezérlőszavakat emeli ki.
- A nyíl jelzi a robot irányát, a rombusz az aranyat, a téglalap a falat.
- A forrásban külön kiemelés jelzi a következő utasítást és a hibás sort.

## Szerkesztés és futtatás

A beágyazott blokkok, az else ág és a paramétermezők a feladat 7–10. oldalán
bemutatott szerkezetet követik. Az értékkifejezés típusa külön menüből választható.
A blokkfa és a forrásnézet ugyanazt a programmodellt jeleníti meg.

A Futtatás, Nyomkövetés és Következő lépés az eszköztárról és billentyűzettel is
elérhető. A robot állapota, a változók, a konzol és a napló minden lépés után frissül.
Az üres változótábla és a nulla arany a tényleges kezdeti állapotot jelöli.

## Ellenőrzött ablakméretek

A felületet 1440×900, 1920×1080 és 1080×720 méretben ellenőriztük, továbbá
nyomkövetés közben és befejezett futás után. A kisebb ablakban a szimulátor
görgethető, így az alsó kézi vezérlők is elérhetők. A hosszú program a blokkfában
görgethető; a külön forrásfül teljes kódnézetet ad.

Az ellenőrzések során javítást kapott a panelek háttérstílusa, a blokkfa behúzása
és a kis ablakban összenyomódó térkép. Az ablak nélküli Qt-tesztek külön betöltik
a Windows fontjait, mert ezen a platformon a betűcsaládok nem töltődtek be automatikusan.

A dokumentációban megőrzött képernyőkép: [nyomkövetés](images/nyomkovetes.png).
A részletes teszteredményeket az [ellenőrzési jegyzőkönyv](verification.md) tartalmazza.
