# Válaszok – 1. kérdezési kör

## 1. kérdés

> Egy fúrási paranccsal mely mezőket tudja kifúrni a robot?

Mindig a robot előtt lévő mezőt fúrja, egyszerre egyetlen mezőt.

## 2. kérdés

> Hogyan számoljuk ki, hogy a robot egy-egy művelete mennyi energiába kerül?

Minden robotműveletnek saját energiaköltsége van, ez műveletenként konfigurálható.

## 3. kérdés

> Hogyan kaphasson újra energiát a robot?

A robot kiinduló mezője egy töltőállomás, ahol külön művelettel teljesen fel lehet tölteni az akkumulátort.

## 4. kérdés

> Mi történjen, ha a robotnak nincs elég energiája egy művelethez?

Ha a robot energiája 0-ra vagy az alá csökken, az akkumulátor lemerül, és a program hibával leáll.

## 5. kérdés

> Mi alapján dőljön el, hogy beomlik-e egy járat?

Ha a robot fúrás után olyan mezőre kerül, amelynek 8 szomszédja közül legalább 6 üres, a bánya beomlik. Más esetben
nincs beomlás.

## 6. kérdés

> Hogyan változzon meg a térkép egy beomlás után?

Beomláskor a bánya használhatatlanná válik, a robot megsemmisül, és a program hibával leáll. A térkép további állapota
ezért nem releváns.

## 7. kérdés

> Mi történjen a robottal, ha éppen ott áll, ahol beomlik a járat?

Beomláskor a robot megsemmisül, és a program hibával leáll.

## 8. kérdés

> Hogyan védjen egy lerakott támasz a beomlástól?

A támasztékkal ellátott mező a beomlás szempontjából nem számít üresnek.

## 9. kérdés

> Mi szabja meg, hogy hány támaszt rakhat le a robot?

A támasztékok száma nem korlátozott.

## 10. kérdés

> Milyen adatokat tudjon lekérdezni a robotprogram, hogy meg tudja tervezni a fúrást és fel tudja mérni a beomlás
> veszélyét?

A robot meg tudja vizsgálni, hogy az előtte lévő fal átfúrása biztonságos-e, és hogy az előtte lévő átfúrható fal
tartalmaz-e aranyat.
