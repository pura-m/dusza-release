# Mesterséges intelligencia használata

## Eszközök és azonosítók

- **OpenAI Codex**: a projektet a helyi fájlrendszerben szerkesztő fejlesztői ügynök.
- **Modellcsalád: GPT-6**, a munkamenetben rendelkezésre álló rendszerinformáció szerint.
  A pontos modellkiadás/snapshot és a Codex kliens buildszáma nem volt elérhető
  ellenőrizhető adatként; ezekhez nem rendelünk kitalált verziószámot.
- **Kitöltendő a csapat által a beadás előtt:** a felületen vagy munkamenetnaplóban
  látható pontos modellazonosító: `________________`; Codex kliensverzió: `________________`.
- Alkalmazott helyi készség: `design-taste-frontend` (tasteskill v2), az
  alkalmazásképernyőkre vonatkozó rész. Kiosztott stílus: True-black flat,
  seed 1087760520; natív Qt-megvalósítás, saját rajzolt térképpel.

## Felhasználás és arány

Az AI feldolgozta a 19 oldalas feladatot és annak blokkábráit, megtervezte és
megírta az interpretert, a szerkesztőmodellt, a PySide6 GUI-t, az automatizált
teszteket, a build- és csomagolósegédeket, valamint a dokumentációt.
A most létrehozott projektkód becsült AI-val előállított aránya **közel 100%**;
ez nem tartalmazza a Python, Qt és egyéb külső könyvtárak kódját.
Az egyedi robotikont a csapat adta meg `RobotNbg.png` néven; az AI a képfájl
módosítása nélkül illesztette a térképes megjelenítésbe.

Az utólagos felületegyszerűsítés és a szöveges editor is AI segítségével készült.
A kötelező blokkos mód megmaradt; az új szöveges szerkesztést, közös visszavonást,
félkész program mentését és a hibás kód futtatásának tiltását külön Qt-tesztek ellenőrzik.
Az AI készítette a kapcsolható belső nézetet, a procedurális grafikát és a hozzá
tartozó teszteket is. Külön ellenőrzés igazolja a fal mögötti arany takarását,
a rajzolás mellékhatásmentességét, a nézetváltás állapotmegőrzését és a naplóegyezést.
Az AI állította vissza elsődlegesnek a blokkos szerkesztőt, a választható szöveges
mód megtartásával; a kereshető szintaxissegéd szövegét, másolható mintáit és tesztjeit
is elkészítette.

## Ellenőrzés

A nyelvi viselkedést a PDF alapján, előre rögzített elvárt naplókkal teszteltük.
A hivatalos 11–12. oldali példa teljes naplójára pontos szövegegyezés a feltétel.
A GUI valódi Qt-widgetekkel tesztelt; a forrásnézet, a mentés, a kézi vezérlés és
az időzített futás közös állapotát integrációs tesztek ellenőrzik. A képernyőképeket
az AI ténylegesen megtekintette, majd javította a látható hibákat. A lefuttatott
ellenőrzések bizonyítékait a `docs/verification.md` tartalmazza.

Az AI által írt teszt önmagában nem független bizonyíték minden lehetséges bemenetre.
A csapat saját ellenőrzésének tényleges résztvevői és módszerei a beadás előtt
rögzítendők: `________________________________________________`.

## Öt tényleges használati eset

1. **Specifikáció értelmezése.** Az AI észrevette, hogy a PDF 4. oldalának else-behúzási
   mondata ellentmond a példáknak és a 10. oldalnak. Az utóbbiakat követő döntést
   dokumentálta, és külön tesztet írt az egymásba ágyazott else-ágak társítására.
2. **Típus- és hibaprioritás-kezelés.** Az AI külön ellenőrzést írt a Pythonban
   egészszám-leszármazott boolean kizárására, valamint az első operandus azonnali
   típusellenőrzésére. A `false and missing` esetet is tesztelte a rövidzár tiltása miatt.
3. **Nem lineáris blokképítés.** Az AI automatizáltan végigépítette a PDF 3.1–3.9.
   szerkesztési lépéseit, a `while megy` blokkal kezdve. A végső forrást a PDF
   bemutatóprogramjával pontosan összehasonlította.
4. **Hibás felületi megjelenítés javítása.** Az első offscreen Qt-képernyőképeken
   minden betű négyzetként látszott. Az AI megállapította, hogy a platformnak nincs
   betöltött betűcsaládja, majd a teszt- és képernyőképsegédben betöltötte a Windows fontjait;
   külön javította az öröklődő háttérstílust és a kisebb ablakban fedésbe kerülő elemeket.
5. **Blokkmezők ellenőrzésének szigorítása.** A felülvizsgálat kimutatta, hogy a
   teljes utasítás parse-olása önmagában túl megengedő lehet egy simpleval mezőnél.
   Az AI mezőnkénti tokenellenőrzést és regressziós tesztet adott hozzá, így a
   `1 + 2` vagy egy új sor nem csempészhető egyszerűérték-mezőbe.

Más AI-eszköz használata vagy emberi felülvizsgálat e dokumentumban nincs
megtörténtként feltüntetve. Ha a csapat később ilyet végez, a tényleges adatokat ide
vezesse fel: `________________________________________________`.
