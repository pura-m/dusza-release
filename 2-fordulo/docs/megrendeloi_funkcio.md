# Megrendelői funkció
MineScript – Bányászat

## 1. Mit szeretne a megrendelő?

A robot eddig kész járatokban mozgott. Az új feladatban saját járatot is tud fúrni.
Ehhez energiát használ. Meg kell tervezni, merre menjen, mert a bánya beomolhat.
Támaszokkal lehet biztonságosabbá tenni a fúrást.

A működést a **valaszok_1kor.md** fájlban kapott szervezői válaszok alapján készítettük.
A válaszokban nem részletezett dolgokról a 3. oldalon írjuk le a saját döntéseinket.

## A kapott szabályok

- Egy fúrás mindig a robot előtti egyetlen mezőt érinti.
- Minden robotművelet energiaköltsége külön beállítható.
- A robot kezdőmezője töltőállomás. Külön művelettel teljesen feltölthető az akku.
- Ha az energia 0-ra vagy az alá csökken, a program hibával leáll.
- Fúrás után az új mező nyolc szomszédjából legalább hat üres esetén beomlik a bánya.
- Beomláskor a robot megsemmisül, a bánya használhatatlanná válik.
- A támaszos mező nem számít üresnek. A támaszok készlete nem korlátozott.
- A program lekérdezheti, hogy az előtti fal fúrása biztonságos-e, és van-e benne arany.

## Egy egyszerű példa

Az `r` a fúrható fal. A robot balról néz felé.

```text
Támasz nélkül       Támasz lerakása után
..#                 ..#
>r.                 Tr.
..#                 ..#

6 üres szomszéd      5 üres szomszéd
beomlás             biztonságos fúrás
```

A **T csak az ábrán jelöli a támaszt**; a pályafájlba nem ezt a betűt kell írni.
A robot induló mezője támasz nélkül üresnek számít.
Egy támasz ezen a példán pont elég ahhoz, hogy hat helyett öt üres szomszéd legyen.

<!-- oldaltörés -->

## 2. Parancsok és energia

| Parancs vagy lekérdezés | Jelentése |
| --- | --- |
| `mine.drill` | Kifúrja az előtti fúrható falat, és belép a helyére. |
| `mine.support` | Támaszt rak a robot mezőjére. |
| `mine.charge` | A kezdőmezőn teljesen feltölti az akkumulátort. |
| `mine.energy` | Visszaadja a maradék energiát. |
| `mine.supports` | Megadja a lerakott támaszok számát. |
| `mine.safe` | Igaz, ha az előtti fal beomlás nélkül fúrható. |
| `mine.hasGold` | Igaz, ha az előtti fúrható fal aranyat tartalmaz. |
| `mine.risk` | Igaz, ha az előtti fal fúrása beomlást okozna. |
| `mine.scan` | Megadja az előtti mező típusát. |

A lekérdezéseket a `set` jobb oldalán használjuk:
`set biztonsagos to mine.safe`.
A safe, hasGold és risk logikai értéket ad: `true` vagy `false`.
A többi lekérdezés egész számot ad. A kis- és nagybetű számít: **mine.hasGold**.

A scan kódjai: **0** üres, **1** átfúrhatatlan fal vagy térképszél,
**2** arany, **3** fúrható fal, **4** aranyos fúrható fal.
A régi `isThere` minden kőzetet falnak lát; a szabadon fekvő aranyat az `isThere 2` keresi.

## Alapbeállítások

| Művelet | Energia |
| --- | ---: |
| Egy mező előrelépés / egy bal negyedfordulat | 1 / 1 |
| Arany begyűjtése | 3 |
| Fúrás, belépéssel együtt | 10 |
| Támasz lerakása | 5 |
| isThere / mine.scan / mine.safe / mine.hasGold / mine.risk | külön-külön 1 |
| mine.charge / mine.energy / mine.supports | külön-külön 0 |

A kezdő energia és az akkumulátor kapacitása alapból **100**.
A kapacitás 1–100000 között, minden művelet ára külön 0–1000 között állítható.

Előbb ellenőrizzük a kérést, utána levonjuk az energiát, és csak azután hajtjuk végre.
Ha a levonás lemerítené az akkumulátort, a művelet már nem történik meg.
Például 10 energiából a 10-es fúrás lemerülést okoz. 11 energiából sikerülhet,
és 1 marad. A kijelzett energia nem megy 0 alá.
A listák, változók, feltételek és a print nem fogyasztanak robotenergiát.

<!-- oldaltörés -->

## 3. Saját döntéseink

Ezeket a szervezői válaszok nem írták le teljesen, ezért mi döntöttünk róluk.

1. **A fúrás előre is léptet.** Így egyértelmű, melyik új mező szomszédjait kell
   megvizsgálni. A belépésért nem vonunk le még külön lépési költséget.

2. **A ponttal jelölt mező üres, ha nincs rajta támasz.** Az arany, a kőzet és a térképen kívüli
   hely nem üres. Ez követi a régi üres/arany/fal megkülönböztetést.
   A robot és a töltő jelenléte önmagában nem helyettesít támaszt.

3. **Csak fúrás után vizsgálunk beomlást.** A sima járás, az érzékelés és az
   aranygyűjtés nem indít beomlást. Így a már meglévő járatokban lehet közlekedni.

4. **A támasz a robot mezőjére kerül.** Mezőnként egy lehet, aranyra is rakható.
   Az arany megmarad. Támaszt leszedni nem lehet, mert a korlátlan készlet mellett
   nem szükséges visszagyűjteni. Nincs védőtávolsága.

5. **Az energia ára előre fizetendő.** Így a lemerült robot már nem mozog vagy fúr.
   A hibás cél vagy paraméter nem fogyaszt energiát.
   A megadott alapárak saját értékek; a fúrás drágább a járásnál.

6. **Lépésnél mezőnként, fordulásnál bal negyedfordulatonként fizetünk.**
   A `turn by 3` és a kézi Jobbra gomb három fordulat árát használja.
   Hosszú mozgás közben a hiba előtt már megtett lépések megmaradnak.
   Nulla lépés vagy fordulat ingyenes.

7. **A töltés külön parancs.** Nem indul el automatikusan a töltőre érve.
   Az esetleges töltési költséget a feltöltés előtt vonjuk le.
   Ezt még működő robottal kell kezdeményezni.

8. **Az aranyos fal egy aranyat tartalmaz.** Jele `g`; a sima fúrható falé `r`,
   az átfúrhatatlané `#`. Fúrás után az arany a mezőn marad, és külön gyűjthető be.
   Így a régi `mine here` parancsnak továbbra is van szerepe.

9. **A safe csak a beomlást vizsgálja.** Nem mondja meg, hogy van-e elég energia.
   Nem fúrható mezőn a safe, risk és hasGold hamis. A lekérdezéseknek is van
   energiaköltségük; az energia lekérdezése a saját költsége utáni értéket adja.
   A felület kirajzolása nem fogyaszt energiát.

10. **Végzetes hibánál az alkalmazás bezárul.** Ezt a csapat külön kérte.
    Lemerülés vagy beomlás után 1-es hibakóddal kilép, kézi vezérlésnél is.
    Előtte lezárja a programnaplót, és a mentetlen kódról, pályáról külön másolatot
    készít. Újraindítás után ez megnyitható. Beomlás után nincs új bejárható omladéktérkép.

<!-- oldaltörés -->

## 4. Példák, napló és hibák

Az első oldali pályán ez a program biztonságosan fúr:

```text
mine.support
set biztonsagos to mine.safe
print biztonsagos
mine.drill
```

Alapbeállításokkal a konzol **true**, a napló pedig:

```text
1 mine.support 95
2 mine.safe true
3 print true
4 mine.drill 84
EOR
```

Támasz nélkül ugyanezen a pályán ez a program beomlást okoz:

```text
set biztonsagos to mine.safe
print biztonsagos
mine.drill
```

A konzol bezárás előtt **false**, a fájlba írt napló:

```text
1 mine.safe false
2 print false
3 mine.drill collapsed=2:2 E_COLLAPSE
EOR
```

A `2:2` a fúrás helye: második sor, második oszlop.
Minden végrehajtott sor azonnal bekerül a naplóba.
A rendesen és a hibával befejezett futás is EOR-ral zárul.
A megszakított futásnál nincs EOR. Új futtatáskor a napló felülíródik.
A kézi vezérlés lépései nem kerülnek a robotprogram naplójába.

| Hibakód | Oka |
| --- | --- |
| E_NOT_DRILLABLE | Nincs fúrható fal a robot előtt. |
| E_NOT_CHARGER | A robot nincs a kezdőmezőn, mégis töltene. |
| E_ALREADY_SUPPORTED | A mezőn már van támasz. |
| E_MINING_DISABLED | Régi pályán próbálunk új bányászati parancsot használni. |
| E_NO_ENERGY / E_COLLAPSE | Lemerülés / beomlás; a teljes alkalmazás bezárul. |

Az új pálya és minden energiabeállítás menthető. A fájl elején a
`!minescript2` sor tárolja a kapacitást és a 13 költséget.
A mentés a kiinduló pályát és a kódot őrzi meg.
A régi pályák fejléc nélkül működnek, változatlan viselkedéssel és naplóval.
Az új műveletek szöveges és blokkos módban is használhatók.
