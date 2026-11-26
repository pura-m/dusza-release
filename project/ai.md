# Mesterséges intelligencia használata

## Eszközök és modellek

- **OpenAI Codex**, a helyi projektet szerkesztő fejlesztői ügynök.
- **GPT 6 Astra, Extra High**: a csapat által 2026. november 7-én megerősített,
  a felületen látható modellnév és beállítás. Dátumozott modell-snapshot nem ismert.
- Helyben ellenőrzött eszközverziók: **Codex CLI 0.164.0-alpha.11.1** és
  **VS Code Codex-bővítmény 26.1021.22027**.
- A felülettervezést a `design-taste-frontend` helyi készség (tasteskill v2)
  is segítette; a csapat `design.md` előírásait követtük a natív Qt-felületen.

## Felhasználás és arány

A csapat által megadott becslés szerint a saját projektkód **közel 80%**-a készült
MI segítségével; ebbe a Python, Qt és más külső könyvtárak nem számítanak bele.
Az MI a feladat értelmezésében, a Python-interpreter, a blokkos és szöveges
szerkesztő, a szimulátor és a súgó megvalósításában, valamint tesztek,
csomagolóeszközök és dokumentáció készítésében vett részt. A későbbi felületi
áttervezés, mozgatható üvegpanelek, kamera, méretezés és stabilitási javítások
szintén MI segítségével készültek.

A robotikont és a gyémántcsákány eredeti modelljét a csapat biztosította.
Az MI a robotképet változtatás nélkül illesztette be, a külső csákánymodellhez
renderelési és beállítási eszközt készített. A csapat által kézzel beállított
végleges póz rögzített képként került a játékba. A Montserrat betűkészlet és
az eredeti csákánymodell külső alkotás; forrásuk és licenceik a
`docs/assets.md` fájlban szerepelnek (a beadandóban: `forras/docs/assets.md`).

## Ellenőrzés és javítás

A 19 oldalas feladatleírás, a blokkábrák és a szervezők pontosításai alapján
ellenőriztük a működést. A nyelvi tesztek előre rögzített elvárt naplókkal,
a PDF hivatalos példája bájtra pontos összehasonlítással ellenőriz.
A GUI-t valódi Qt-felületelemekkel, eseményekkel és megtekintett képernyőképekkel
vizsgáltuk; a videóforgatókönyv szerkesztési lépéseit is teszteltük.

Az automatizált ellenőrzések 363 sikeres tesztet, 15 önálló EXE-próbát és
Windows GUI-indítást/bezárást tartalmaznak. A csomagolt saját Python-modulokat
és grafikai állományokat összehasonlítottuk a forrással. Fájlírási hibák
szimulálásával javítottuk a napló lezárását, a hibajelzést és a programmentést;
a szervezői pontosítás szerint a megszakított futás naplója EOR nélkül marad.
Az `isThere` félkész szöveges beírásakor jelentkező téves változónévhibát
célzott elemző- és valódi gépelési tesztekkel javítottuk; a blokkmódra váltás
után is szenzorművelet marad, és a kész sor a megfelelő logikai értéket adja.
Részletek: `docs/verification.md` és `docs/pdf-audit.md` a forrásmappában.

A teszteket is MI segítségével készítettük; ezek nem helyettesítik a hivatalos
versenybemenetek futtatását vagy a csapat saját bemutatóvideóját.

## Öt konkrét használati eset

1. **Követelmények értelmezése.** Az MI felismerte a PDF 4. oldalának else-behúzásra
   vonatkozó ellentmondását a példákkal és a 10. oldallal. Az utóbbiakat követő
   megoldást dokumentálta, és tesztelte az egymásba ágyazott else-ágak társítását.
2. **Típusok és hibaprioritás.** Az MI külön kezelte a Python `bool` és `int`
   típusát, és tesztelte a bal oldali operandus azonnali típusellenőrzését.
   A `false and missing` próba a rövidzár nélküli kiértékelést ellenőrzi.
3. **Nem lineáris blokképítés.** Az MI valódi blokkablakokkal végigépítette a PDF
   3.1–3.9. lépéseit, a még nem inicializált `megy` változót használó ciklussal kezdve.
   A kész forrást pontosan összevetette a bemutatóprogrammal.
4. **Hibás megjelenítés javítása.** Az ablak nélküli Qt-próbákon először négyzetek
   helyettesítették a betűket; az MI javította a tesztkörnyezet betűkészlet-betöltését.
   A megtekintett képek alapján a kisebb ablakokban egymást fedő elemeket is javította.
5. **Blokkmezők ellenőrzése.** A felülvizsgálat során az MI felismerte, hogy a teljes
   utasítás elemzése túl megengedő lehet egy egyszerűérték-mezőhöz. Mezőnkénti
   ellenőrzést és teszteket adott hozzá, így például a `1 + 2` vagy egy új sor nem
   kerülhet egyetlen egyszerű értéket váró mezőbe.
