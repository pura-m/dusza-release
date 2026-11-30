# A MineScript listaműveletei

A robot menet közben is eltárolhat újabb adatokat egy név alatt. Így például ugyanaz a program különböző hosszúságú útvonalakat jegyezhet fel.

A dinamikus lista azért megfelelő, mert futás közben bővíthető, útvonalat vagy
bejárandó mezők adatait is tárolhatja. A rögzített méretű tömbhöz képest nem kell
előre méretet választani. A szótárhoz képest egyszerűbb a nyelvtana és a blokkos
szerkesztése; koordinátapárok keresése viszont több utasítást igényelhet.

### Nyelvtan

A régi tokenizálás, behúzás, konstanshatár (0–100) és vezérlési mélység változatlan.
Új névként nem foglalunk le korábbi azonosítókat: a pontot tartalmazó műveletnevek
a régi nyelvben nem lehettek változónevek. A pont a műveletnév része, nem általános
objektumelérés. A `simpleval` és `identifier` a korábbi nyelvtan szerinti.

```ebnf
list_statement = "list.new", " ", identifier
               | "list.clear", " ", identifier
               | "list.append", " ", identifier, " ", simpleval
               | "list.remove", " ", identifier, " ", simpleval
               | "list.set", " ", identifier, " ", simpleval, " ", simpleval ;
list_expression = "list.length", " ", identifier
                | "list.get", " ", identifier, " ", simpleval ;
```

A listakifejezések a `set név to kifejezés` jobb oldalán használhatók.
A létrehozás üres listát ad; a hozzáadás a végére illeszt; törlés után a későbbi
elemek indexe eggyel csökken. Az index egész szám, 0-tól indul, a hossz alatti.
A `list.length` üres listán 0. A `list.get` üres listán hibás indexet jelez.
A listák külön méretkorlátot nem kapnak; az eredeti 1000 soros futáskorlát továbbra is érvényes.

<!-- oldaltörés -->

## Típusok és másolás

Egy lista egész vagy logikai elemeket tartalmaz. Az első hozzáadás meghatározza
az elemtípust; az ürítés, újralétrehozás és utolsó elem törlése ezt megőrzi.
Listába lista nem kerülhet. `set b to a` független listamásolatot ad; későbbi
módosítása nem hat az eredetire. Egy már tipizált célba csak azonos elemtípusú
vagy még tipizálatlan üres lista másolható; utóbbi megtartja a cél típusát.
A változó típusa továbbra sem cserélhető skalár és lista között.
Listákon nincs összehasonlítás, aritmetika, logikai művelet vagy feltételvizsgálat.
A `print` listát is kiírhat: `[7,9]`, `[true,false]`, `[]`.

### Hibák és kiértékelés

| Kód | Ok |
| --- | --- |
| E_UNINITIALIZED | A listanév vagy valamely operandus még nem létezik. |
| E_NOT_LIST | A listaművelet célja nem lista. |
| E_LIST_INDEX | Nem egész vagy határon kívüli index. |
| E_LIST_TYPE | Hozzáadott/módosított elem típusa eltér, vagy az elem maga lista. |
| E_TYPE_MISMATCH | Értékadáskor változó- vagy rögzített elemtípus cseréje. |

Az operandusok balról jobbra értékelődnek ki, utána a cél listatípusát és az indexet
ellenőrizzük. A típusellenőrzés megkülönbözteti a logikai és az egész értéket.
Az első hiba leállítja a műveletet; az eredeti lista változatlan marad.

<!-- oldaltörés -->

## Napló és példa

Egy listaművelet egy végrehajtott forrássor. A napló az API nevét, listanevet,
kiértékelt operandusokat, lekérdezéskor a visszaadott értéket, hibánál a hibakódot
tartalmazza. A hibáig kiértékelt paraméterek megmaradnak. A sor azonnal fájlba kerül.
Az EOR, megállítás, hibás befejezés és sorlimit korábbi szabályai változatlanok.

```text
list.new ut
list.append ut 3
set n to list.length ut
set irany to list.get ut 0
print ut
```

Elvárt konzol: `[3]`. Elvárt napló:

```text
1 list.new ut
2 list.append ut 3
3 list.length ut 1
4 list.get ut 0 3
5 print [3]
EOR
```

A blokkos felület külön listaművelet-csoportot ad; az indexek és elemek számként,
logikai értékként vagy névként választhatók. A kiolvasás és hossz a set értékblokkjai.
Szövegre váltáskor minden mező egyértelműen visszaállítható. A Változók panel
lépésenként megmutatja az elemtípust és a tartalmat. Az F2 súgó példát is ad.
