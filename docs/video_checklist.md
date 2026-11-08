# Bemutatóvideó ellenőrzőlistája

Forrás: a PDF 17–19. oldala. A táblázat az alkalmazás funkcionális ellenőrzését
különbözteti meg a még elkészítendő videófelvételtől. A videó legfeljebb 15 perc,
500 MB; az 1–9. pont legfeljebb 10 perc, a 10. pont legfeljebb 5 perc.

Javasolt felbontás: 1920×1080. Induláskor a játéknézet látható; F9-cel válthatsz
a teljes magasságú szerkesztőre. A panelek címével és sarokfogantyújával adj több helyet annak,
amit éppen bemutatsz. Blokképítés előtt válts a **Blokkok** fülre; közben többször
válts át a **Kód** fülre is, hogy látszódjon a változásokat követő szöveges forrás.
A Kód fül szöveges szerkesztése külön extra funkció,
nem helyettesíti a 3. pontban kért blokképítést.

A kibontott beadandó gyökeréből az indítás:
`.\bin\robot.exe forras\examples\input_video.txt output_video.txt`.
A táblázat rövid parancsaiban a bemenetek a forrásmappa `examples/` könyvtárából származnak.

| PDF-pont | Művelet és várt eredmény | Funkcionális ellenőrzés | Felvétel |
| --- | --- | --- | --- |
| 1 | `robot.exe examples/input_video.txt output_video.txt`: üres program | EXE grafikus indítási próba; Qt-betöltési teszt | [ ] |
| 2 | Térkép 5×10, robot 3. sor 1. oszlop, kelet; szenzor üres | robot- és GUI-teszt, képernyőkép | [ ] |
| 3.1 | Új `while megy`, program végére. A megy még nincs inicializálva | test_video + tényleges Qt-párbeszédablak teszt | [ ] |
| 3.2 | Kijelölt while mögé `print count` | test_video | [ ] |
| 3.3 | While törzsébe if-else, feltétel `arany` | test_video | [ ] |
| 3.4 | If ág végére `step forward 1`, majd else ág végére ugyanaz | test_video | [ ] |
| 3.5 | If-ági step mögé `mine here` | test_video | [ ] |
| 3.6 | Mine mögé `set count to count + 1`; értékblokk `+` | test_video | [ ] |
| 3.7 | If-else elé `set arany to isThere 2` | test_video | [ ] |
| 3.8 | If-else mögé `set fal to isThere 1`, mögé `set megy to not fal` | test_video | [ ] |
| 3.9 | While elé `set megy to true`, elé `set count to 0` | pontos forrásegyezés a hivatalos programmal | [ ] |
| 4 | F5, végállapot és konzol, Ctrl+L napló | időzített Qt-futás, közös motor és élő fájl ellenőrizve | [ ] |
| 5 | Ctrl+S: térkép+program mentése, kilépés, az így mentett bemenet újraindítása, F5, napló | betöltött program futása és eredeti térkép mentése tesztelve | [ ] |
| 6 | F6, F10 léptetés végig, változók, több Ctrl+L | léptetés és automatikus futás teljes naplója egyezik; élő fájl ellenőrizve | [ ] |
| 7 | F6, az első aranymező eléréséig léptetés, kézi Bányászás, minden további arany és falnak menés | valódi controllerrel mind a 8 arany, változatlan kézi napló és falnál megállás tesztelve | [ ] |
| 8.1 | Set változónév `while`, majd `9lives`: elutasítás | tényleges Qt-blokkablak, tiltott Beszúrás | [ ] |
| 8.2 | If arany végére `if true`, bele `print 1`; új vezérlőblokk ott már tilos. Futtatás után részfa törlése | Qt-blokkablakos beszúrás, negyedik szint elutasítása; futás után 4 darab `1` és a végső `4`; törlés után pontos forrásegyezés | [ ] |
| 8.3 | Program végére `mine here`, futtatás: E_NO_GOLD; blokk törlése | Qt-blokkablak, időzített futás, látható hibakód, `14 mine here E_NO_GOLD` és EOR a fájlban | [ ] |
| 8.4 | Program végére `while true`, bele `print 1`; Azonnal sebesség, F5: limit; részfa törlése | Qt-blokkablak, időzített futás, pontos 1001 naplósor, látható limit; törlés után újra helyes normál futás | [ ] |
| 9 | Alapértelmezett játéknézet, bal alsó editor, minimap; panelek mozgatása/méretezése, elrejtés és visszahozás; F9 nézetváltás; W/A/D/E kézi vezérlés; szöveges szerkesztés és közös visszavonás | játéknézet, panelek, fókusz, állapotmegőrzés, naplóegyezés és szöveges editor tesztelve | [ ] |
| 10 | A közös léptethető motor vagy hibaprioritás magyarázata, saját hangalámondással | megvalósítás és szakmai vázlat lent; felvétel nem készült | [ ] |

## A normál program várt végállapota

- 64 feldolgozott programsor, utolsó naplóbejegyzés `13 print 4`, majd `EOR`.
- Robot: **3. sor, 9. oszlop**, keletre néz; szenzor: **fal**.
- Arany: **4 / 8 rög**, felfedezett mezők: **10**.
- Konzol: `4`.
- Változók: `count = 4`, `megy = false`, `arany = false`, `fal = true`.

A felületen a koordináták 1-től számozottak. A kézi gyűjtést a 3. sor 3. oszlopán
lévő első aranyrögön kezdd, még a program `mine here` sora előtt. Az aktuális
program megszakad; a kézi aranyszámláló nő, a program `count` változója nem fut tovább.
A félbehagyott nyomkövetés output fájljában csak a végrehajtott sorok maradnak,
EOR nélkül. Mutassátok meg, hogy léptetéskor azonnal frissül a fájl, egy új
nyomkövetés indításakor pedig felülíródik.

## A 10. pont szakmai magyarázatának vázlata

Ez vázlat a csapat saját bemutatójához, nem állítás arról, hogy a csapat mit tanult.

1. Mutasd meg a `core/interpreter.py` `step()` függvényét és a függő utasítások vermét.
2. Magyarázd el, miért kell a while-fejet visszatenni a verembe, és az else-sornak
   önálló lépést adni. Ez biztosítja a pontos sorrendet és az utasításszámot.
3. A `core/runtime.py` példáján hasonlítsd össze a `true + missing` és
   `missing + true` hibáját: az első operandus típusa rögtön ellenőrződik.
4. Mutasd meg, hogy a `false and missing` is hibás: a MineScriptben nincs rövidzár.
5. A `core/logger.py` és `tests/test_logging.py` segítségével mutasd be az API-adatok
   fokozatos felépítését és a hivatalos naplópélda teljes egyezését.
6. A tényleges saját nehézségeket, próbálkozásokat és tanulságokat a csapat fogalmazza meg.

## A felvétel után

- [ ] Minden pont jól olvasható és követhető, a napló megnyitása is ténylegesen látható.
- [ ] A teljes videó és mindkét rész időtartama a PDF korlátain belül marad.
- [ ] A bemutatott EXE az utolsó forrásból készült.
- [x] Az `ai.md` a csapat által megadott modellnevet és a helyben ellenőrzött eszközverziókat tartalmazza.
- [ ] `project.zip`, `bemutato.mp4` és a tényleges versenybemenetekből készült
  `results.zip` a csapat előírt beadási helyére került.

A fejlesztés során nem történt SFTP-feltöltés, és videó sem készült.
