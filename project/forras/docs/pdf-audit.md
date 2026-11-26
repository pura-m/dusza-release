# PDF szerinti megfelelőségi vizsgálat

Dátum: **2026. november 7.** Vizsgált alkalmazás: a `6d55490` kiadás futási forrásai
és `dist/robot.exe`. Az audit csak tesztet és dokumentációt egészít ki; futási kódot
nem módosít. A teljes beadás még nincs kész, de az ellenőrzött programfunkciókban
nem találtunk igazolt eltérést a feladat követelményeitől.

A beadandó csomagját **november 8-án** rendeztük: külön `forras/` és `bin/`,
a kötelező magyar dokumentumok a ZIP gyökerében. Az ezt követő `isThere`-javítás
a hiányos szenzorhívás félrevezető változónévhibáját szünteti meg; a nyelvtani és
futási szabályok változatlanok. A friss tesztkészlet 363 esetből áll, a bináris
újraépült. A kiadási repóban csak a feltöltendő `project.zip` marad.
Aktuális eredmények: [verification.md](verification.md).

Elsődleges forrás: **Robotszimulátor.pdf**, Dusza 2026/2027 I. forduló, 19 oldal.
SHA-256: `DC8412A64B2AD4620BD1F39EB490A008EA587129CFE1DBF6CC308CAE9AC3208C`.
A PDF-et ismét kinyertük; mind a 19 oldal szövege egyezik a vizsgált példánnyal.
A blokkábrákat is megtekintettük. A csapat által továbbított szervezői pontosításokat
szintén figyelembe vettük: Pythonban működő interpreter, külső böngésző/alkalmazás
indításának tiltása, magyar build.md és ai.md, valamint folyamatos naplóírás és
félbehagyott nyomkövetés EOR nélküli naplója.

## A program ellenőrzése

| Követelmény | Eredmény és bizonyíték |
| --- | --- |
| 1–2. oldal: két fájlparaméter, külön `-q` mód, 1–15-ös térkép, minden szimbólum és irány | Megfelel az ellenőrzött esetekben. A csendes mód felhasználói beavatkozás nélkül fut és kilép; stdout/stderr üres. |
| 3–4. oldal: EBNF, minden utasítás és művelet, ASCII nevek, betűérzékenység, tiltott kulcsszavak, 0–100 literál | A lexer/parser tesztjei és a blokkszerkesztő ellenőrzései sikeresek. A hiányos és szerkezetileg hibás blokk nem kerül a programba. |
| 5. oldal: egész/logikai típus, nincs implicit konverzió, rögzített típus, globális változók, balról jobbra ellenőrzés, nincs rövidzár | A szemantikai és hibaprioritási tesztek sikeresek; az ismeretlen nevek szerkesztéskor megadhatók, a hiba futáskor keletkezik. |
| 6. oldal: step/turn/mine/isThere/print és mind a hét hibakód | Az API-, hibakód- és EXE-próbák sikeresek; a többmezős haladás érinti a köztes mezőket, aranyat nem vesz fel automatikusan. |
| 7. oldal: két kódnézet, blokkos szerkesztés, lassított futás, léptetés, változók, új futás alaphelyzetből | Valódi Qt-widgetekkel ellenőrzött; a két nézet ugyanazt a programot és motort használja. |
| 8–10. oldal: menükből építés, nem lineáris beszúrás, értékblokkok, három vezérlőszint, részfatörlés | A teljes 3.1–3.9. építési sorrend valódi blokkablakokkal sikeres. A 8.2. próba a negyedik szintet elutasítja, majd futtatás után teljes részfát töröl. |
| 11–12. oldal: pontos naplóformátum, while/else sorszámok, kiértékelt API-adatok, első hiba, EOR | A hivatalos példa bájtra pontosan egyezik; minden sikeres sor után az output fájl azonnal olvasható. |
| 12. oldal: 1000 soros korlát, pontosan 1000-ből befejeződő program, üres program | Sikeres határesetek; limitnél az 1001. naplósor a limitjelzés, EOR nélkül. Üres program: egy EOR sor. |
| Szervezői pontosítás: félbehagyott nyomkövetés, újraindítás | Megszakításkor csak a végrehajtott sorok maradnak, EOR nélkül. Új futás felülír; Szünet/Folytatás hozzáfűz. Leállítás, kézi vezérlés, alaphelyzet, bemenetváltás és bezárás ellenőrizve. |
| 12–13. oldal: robot, irány, felfedezett terület, szenzor és aranyszám | A térkép és kijelzések közös robotmodellt használnak. A szenzor kijelzése önmagában nem fedez fel mezőt. |
| 13. oldal: kézi irányítás megszakít, nem naplóz; falnál megáll | A bemutatópálya mind a 8 aranya összegyűjtve a controller kézi műveleteivel; egér- és billentyűvezérlés külön tesztelt. |
| Szervezői technológiai feltételek | A logika és az interpreter Python; a GUI natív PySide6. A futási források nem hívnak böngészőt vagy külső alkalmazást. A `-q` mód külső Python-csomagok nélkül is működik. |
| 13–16. oldal: forrás, működő bináris, build.md, ai.md a csomagban | Ellenőrzött ZIP és EXE; 35 saját beágyazott Python-modul kódja pontosan egyezik a jelenlegi forrásból fordított kóddal. A build.md és ai.md magyar, a ZIP gyökerében található. |
| 17–19. oldal: bemutató forgatókönyve | A funkciók tesztelhetők és működnek. A 8.1–8.4. lépések új, valódi Qt-blokkablakos próbája is sikeres; a felvétel még elkészítendő. |

A 8. oldal kifejezetten engedi a menük és beszúrási pozíciók használatát; drag-and-drop
nem kötelező. A 9–10. oldal megengedi a listás értékválasztást. A Kód fül szerkeszthetősége
extra funkció; a videó 3. pontját a Blokkok fülön kell végrehajtani, közben a Kód fülre
váltva bemutatva a szinkront. A PDF 4. oldalán ellentmondó else-behúzást a példák és a
10. oldal egyértelmű szabálya szerint értelmezzük: az else az if szintjén van.

## Lefuttatott ellenőrzések

- A végleges, kiegészített teljes tesztkészlet: **351 sikeres teszt, 47,96 s**.
- A korábbi teljes tesztkészlet újrafuttatása: **350 sikeres teszt, 35,58 s**.
- A kiegészített videóteszt-fájl: **5 sikeres teszt, 14,07 s**, benne az új 8.1–8.4. GUI-próba.
- A változatlan kész EXE: **15 sikeres integrációs eset**, teljes naplóegyezés; külön
  Windows-asztalon valódi GUI-indítás és szabályos bezárás.
- **240 helyi tesztbemenet** feldolgozása az egyszeres Python-folyamatot használó
  batch eszközzel: **1,678 s**, minden output bájtra pontosan egyezik a rögzített
  elvárással, a ZIP gyökerében, megfelelő nevekkel. Ez 16 ismert válaszú eset ismétlése
  csomagolási/áteresztési próbaként, nem 240 független eset és nem hivatalos versenyeredmény.
- Az EXE 35 saját Python-moduljának fordított kódja egyezik; mind a 9 grafikai,
  betűkészlet-, licenc- és QSS-állomány bájtra pontos. A végleges csákánypóz megmaradt.

Az aktuális EXE SHA-256: `E42C7870A5B025E68C67FAA3F3F780259DD9F05618FBEF083BA3E5163D568605`.
Az ellenőrzött csomag részletes adatai a [verification.md](verification.md) fájlban vannak.

## Még szükséges a teljes beadáshoz

| Beadandó | Állapot / teendő |
| --- | --- |
| `project.zip` | Elkészült; a teljes fejlesztői projekt a `forras/`, a futtatható alkalmazás a `bin/` mappában, a magyar `build.md` és `ai.md` a gyökérben. Az SFTP-feltöltés még nincs igazolva. |
| `bemutato.mp4` | A munkamappában nincs kész felvétel. Legfeljebb 15 perc, ebből az 1–9. pont legfeljebb 10 perc, a 10. pont legfeljebb 5 perc; legfeljebb 500 MB. A 10. pont saját szakmai magyarázatához hangalámondás kötelező. |
| Hivatalos `results.zip` | A csapat hivatalos bemenetei még nem álltak rendelkezésre. Az `input.7z` kitömörítése után minden bemenetet futtatni kell, és a kimeneteket a ZIP gyökerébe csomagolni. |
| AI-dokumentáció | A csapat által megadott `GPT 6 Astra Extra High` megnevezés és a helyben ellenőrzött eszközverziók rögzítve. A használat aránya, az ellenőrzési módszerek és öt konkrét eset szerepel benne. |

A PDF 14–15. oldala szerint **2026. november 8., vasárnap 19:00-ig** kell feltölteni
a `project.zip` és `bemutato.mp4` fájlt; a hivatalos `results.zip` határideje **19:30**.
A csapatnak **19:00–20:00** között rendelkezésre kell állnia. Ez a PDF-ben szereplő
magyarországi versenyidőrend; a szervezők esetleges későbbi közlését követni kell.

A tesztek erős ellenőrzési bizonyítékot adnak, de a hivatalos bemenetek eredményét
és a videó zsűriértékelését nem helyettesítik. A teljes beadásra ezért jelenleg
nem állítható 100%-os készültség vagy garantált 300 pont.
