# Felhasználói kézikönyv
MineScript – II. forduló

## 1. A nagy bánya

Ez a kézikönyv az új listakezelést és a bányászatot mutatja be.
A telepítés leírása a **build.md** fájlban van.

Indítsd el a **run_round2.bat** fájlt. Egy 15 × 15 mezős bánya nyílik meg,
amelyben összesen 12 arany van. A mellékelt program ebből kettőt gyűjt be,
majd visszamegy a töltőhöz.

![A nagy bánya a programban.](images/kezikonyv/01-banya.png)

A jobb oldali térkép alatt látod az energiát és a lerakott támaszok számát.
A kék kerettel jelölt kezdőmező a töltőállomás.

A **Bánya** fülön három új gomb van:

- **Fúrás:** kifúrja az előtted lévő fúrható falat, és belép a helyére.
- **Támasz:** támaszt tesz arra a mezőre, ahol állsz.
- **Töltés:** a kezdőmezőn teljesen feltölti az akkumulátort.

![A kézi bányászat gombjai.](images/kezikonyv/02-kezi.png)

A kézi vezérlés megszakítja az éppen futó robotprogramot.
A kézi lépések nem kerülnek bele a program naplójába.

<!-- oldaltörés -->

## 2. Listák használata

A listában több adatot tárolhatsz egy név alatt. Például felírhatod benne
egy útvonal lépéseit. A lista futás közben is bővíthető.

A **Megnyitás** gombbal töltsd be az **examples/input_lists.txt** mintát.
A **Kód** fülön látod a parancsokat. **Nyomkövetés** után a **Lépés** gombbal
haladj soronként. A **Változók** fülön közben változik a lista tartalma.

![A lista futás közbeni értéke a Változók fülön.](images/kezikonyv/03-lista.png)

| Parancs | Mit csinál? |
| --- | --- |
| `list.new adatok` | Üres listát hoz létre. |
| `list.append adatok 7` | A végére teszi a 7-et. |
| `list.set adatok 0 9` | Az első elemet 9-re cseréli. |
| `list.remove adatok 0` | Törli az első elemet. |
| `list.clear adatok` | Kiüríti a listát. |
| `set x to list.get adatok 0` | Kiolvassa az első elemet. |
| `set n to list.length adatok` | Megadja az elemek számát. |

Az első elem sorszáma **0**, a másodiké **1**. Egy listában csak egész számok
vagy csak logikai értékek lehetnek. A logikai értékek: `true` = igaz,
`false` = hamis. Az első elem eldönti a lista típusát; ürítés után is ez marad.

A `set masolat to adatok` külön másolatot készít.
A `print adatok` kiírja a listát a **Konzol** fülre.
A mintaprogram végén ez jelenik meg: `7`, `2`, `[7,10]`.

<!-- oldaltörés -->

## 3. Az új blokkok

Listához válaszd a **Blokkok → Új blokk → Listák** menüt.
Például a **Lista bővítése** blokknál add meg a lista nevét és az új elemet.
A már meglévő neveket és a számokat a legördülő mezőkből is kiválaszthatod.

![Lista bővítése blokk.](images/kezikonyv/04-listablokk.png)

A fúrást, a támaszt és a töltést az **Új blokk → Bányászat** csoportban találod.
Ezekhez nem kell külön értéket megadni.

Ha azt szeretnéd megtudni, hogy biztonságos-e a fúrás, készíts egy **set** blokkot.
A változó neve lehet `biztonsagos`, az értékblokk pedig **Biztonságosan fúrható fal**.
Az **Aranytartalmú fúrható fal** választás az aranyat keresi.

![A biztonság lekérdezése set blokkban.](images/kezikonyv/05-erzekeloblokk.png)

A **Kód** fülre váltva ugyanezeket a műveleteket szövegként látod.
Például: `set biztonsagos to mine.safe`.
A blokkok és a kód ugyanazt a robotprogramot jelentik.

<!-- oldaltörés -->

## 4. A pálya és az energia beállítása

A felső **…** menüben nyisd meg a **Bánya és energiaköltségek…** ablakot.

1. Kapcsold be a **II. fordulós bányászati módot**.
2. A felső szövegmezőben szerkesztheted a térképet.
3. Add meg az akkumulátor kapacitását és a műveletek költségét.
4. Kattints az **Alkalmazás**, majd a főablakban a **Mentés** gombra.

![A térkép és a műveleti költségek szerkesztése.](images/kezikonyv/06-beallitasok.png)

A hosszú beállításlistát görgetni lehet. Minden robotműveletnek külön költsége van,
az érzékelőknek is. Az alapkapacitás 100. Egy fúrás 10, egy támasz 5 energiába kerül.
A kapacitás 1–100000, egy művelet ára 0–1000 lehet.

A térképen `.` az üres mező, `@` az arany, `#` az átfúrhatatlan fal,
`r` a fúrható fal, `g` az aranyos fúrható fal.
A robot jele `^`, `<`, `v` vagy `>`. Pontosan egy robot kell.
A térkép legfeljebb 15 × 15 mezős lehet.

Az alkalmazás a módosítás után alaphelyzetbe teszi a robotot.
A mentés a kiinduló pályát és a kódot tárolja, nem a már kifúrt bányát.
Futás közben a beállítások nem szerkeszthetők.

<!-- oldaltörés -->

## 5. Fúrás, arany és támasz

A **mine.drill** csak a közvetlenül előtted lévő fúrható falat nyitja meg,
és oda is lép. Ha a falban arany volt, azt utána a **mine here** paranccsal gyűjtheted be.

Fúrás után a robot új mezőjének nyolc szomszédját vizsgáljuk, az átlósakat is.
Ha legalább hat üres, a bánya beomlik. A támaszos mező nem számít üresnek.
Támaszból nincs fogyó készlet, de egy mezőre csak egy kerülhet.

Próbáld ki az **examples/input_support.txt** fájlt:

```text
mine.support
set biztonsagos to mine.safe
print biztonsagos
mine.drill
```

![A pálya a sikeres fúrás után: egy támasz és 84 energia.](images/kezikonyv/07-tamasz.png)

A támasz miatt a kiírt érték **true**, vagyis igaz: ezen a pályán biztonságos a fúrás.

| Lekérdezés | Mit mond meg? |
| --- | --- |
| `mine.safe` | Fúrható-e az előtti fal beomlás nélkül? |
| `mine.hasGold` | Van-e arany az előtti fúrható falban? |
| `mine.energy` | Mennyi energia maradt? |
| `mine.supports` | Hány támaszt raktál le? |
| `mine.risk` | Beomlást okozna-e az előtti fal fúrása? |
| `mine.scan` | Milyen mező van előtted? |

Mindegyik a `set` jobb oldalára kerül, például: `set arany to mine.hasGold`.
A scan kódjai: 0 üres, 1 fal vagy térképszél, 2 arany, 3 fúrható fal, 4 aranyos fúrható fal.
A **safe csak a beomlást vizsgálja**: az energiára külön is figyelj.

<!-- oldaltörés -->

## 6. Napló, hibák és helyreállítás

Az új listás és bányászati parancsok is soronként nyomkövethetők.
A **Napló** fülön válaszd ki a naplófájlt, majd indítsd a programot.
Minden végrehajtott sor azonnal bekerül a fájlba.
Új futáskor a fájl korábbi tartalma felülíródik.

![A támaszos példa soronként kiírt naplója.](images/kezikonyv/08-naplo.png)

A befejezett futás végén **EOR** áll. Ha félbehagyod a nyomkövetést,
csak az addig végrehajtott sorok maradnak benne, EOR nélkül.

**Lemerüléskor vagy beomláskor az egész alkalmazás bezárul, 1-es hibakóddal.**
A programnaplót előtte lezárja. A lemerülés kódja **E_NO_ENERGY**,
a beomlásé **E_COLLAPSE**. Már lemerült robotot nem tudsz feltölteni.

Ha volt mentetlen kód vagy pályamódosítás, arról külön helyreállítási fájl készül.
Indítsd újra a programot, majd a felső **…** menüben válaszd a
**Legutóbbi helyreállítás megnyitása** pontot.

![A helyreállítás megnyitása újraindítás után.](images/kezikonyv/09-helyreallitas.png)

Az eredeti bemeneti fájl megmarad. Ha a lemezre nem lehet írni,
a helyreállítási mentés is sikertelen lehet; ezt a program hibakimenete jelzi.
Más futási hibánál, például hibás listaindexnél vagy rossz fúrási célnál,
a szerkesztő nyitva marad, és kiírja a hibát.
