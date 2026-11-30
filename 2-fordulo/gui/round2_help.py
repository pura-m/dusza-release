"""A második fordulóhoz hozzáadott súgótémák tartalma."""

LIST_HELP = '''
<p>A lista futás közben bővíthető, azonos típusú egész számokat vagy logikai értékeket tárol.
Az első elem rögzíti az elemtípust. Az indexek <b>0-tól</b> indulnak; nincs beágyazott lista.</p>
<table cellpadding="5">
<tr><td>list.new adatok</td><td>Üres lista létrehozása vagy ürítése.</td></tr>
<tr><td>list.append adatok 7</td><td>Új elem a lista végére.</td></tr>
<tr><td>list.set adatok 0 9</td><td>Az első elem módosítása.</td></tr>
<tr><td>list.remove adatok 0</td><td>Az első elem törlése; az utána lévők előrébb kerülnek.</td></tr>
<tr><td>list.clear adatok</td><td>Minden elem törlése; az elemtípus megmarad.</td></tr>
<tr><td>set n to list.length adatok</td><td>Elemszám lekérdezése.</td></tr>
<tr><td>set x to list.get adatok 0</td><td>Az első elem kiolvasása.</td></tr>
</table>
<p><code>set masolat to adatok</code> független másolatot készít. A másolat későbbi
módosítása nem módosítja az eredetit. A <code>print adatok</code> a teljes listát írja ki,
például <code>[7,9]</code>. Listán aritmetika, összehasonlítás és logikai művelet nincs.</p>
<p>A Blokkok fülön <b>Új blokk → Listák</b>. A listanév, az index és az érték választható;
a kiolvasás és a hossz a <b>set</b> értékblokkjai között található. A Változók panel
mutatja a listát és elemtípusát. Hosszú értéknél az egérrel előhívható a teljes érték.</p>
<p>Hibák: <code>E_UNINITIALIZED</code> (nem létező név), <code>E_NOT_LIST</code> (nem lista),
<code>E_LIST_INDEX</code> (hibás index), <code>E_LIST_TYPE</code> (hibás elemtípus),
<code>E_TYPE_MISMATCH</code> (változó-/elemtípus cseréje). A hibás művelet nem módosítja a listát.</p>
<p>A listaművelet egy végrehajtott sor. A naplóban a művelet, listanév, kiértékelt
paraméterek, lekérdezésnél az eredmény szerepel: <code>2 list.append adatok 7</code>,
<code>3 list.get adatok 0 7</code>. Az eredeti parancsok naplója változatlan.</p>
'''

MINING_HELP = '''
<p>A fejléc … menüjében a <b>Nagy bánya (15 × 15)</b> egy 225 mezős, 12 aranyat tartalmazó
pályát nyit meg. Ezt indítja a run_round2.bat is. A rövid gyakorláshoz válaszd a <b>II. fordulós mintapálya</b>
műveletet. A pályát a <b>Bánya és energiaköltségek…</b> ablakban szerkesztheted. A beállítások a térképpel és a kóddal együtt
menthetők; új futáskor az eredeti állapot tér vissza.</p>
<p><code>#</code> átfúrhatatlan, <code>r</code> fúrható kőzet,
<code>g</code> aranytartalmú fúrható kőzet. Az isThere továbbra is 0/1/2 értékeket fogad;
minden kőzet akadálynak (1) számít. A részletes <code>mine.scan</code> kódjai:
0 üres, 1 átfúrhatatlan vagy térképszél, 2 arany, 3 fúrható, 4 aranytartalmú fúrható kőzet.</p>
<table cellpadding="5">
<tr><td>mine.drill</td><td>Az egyetlen, közvetlenül előtti fúrható mezőt megnyitja és belép.
Az aranyat a mezőn hagyja; begyűjtéséhez mine here kell.</td></tr>
<tr><td>mine.support</td><td>Támaszt helyez az aktuális mezőre. Korlátlan készlet, mezőnként egy támasz.</td></tr>
<tr><td>mine.charge</td><td>A kiinduló mező töltőállomásán teljesen feltölti az akkumulátort.</td></tr>
<tr><td>set e to mine.energy</td><td>A lekérdezés költsége után maradó energia.</td></tr>
<tr><td>set k to mine.scan</td><td>Az előtti mező részletes kódja; felfedezi a mezőt.</td></tr>
<tr><td>set t to mine.supports</td><td>Lerakott támaszok száma.</td></tr>
<tr><td>set biztonsagos to mine.safe</td><td>Igaz, ha az előtti fal fúrható és fúrása nem okoz beomlást.</td></tr>
<tr><td>set arany to mine.hasGold</td><td>Igaz, ha az előtti fúrható fal aranyat tartalmaz.</td></tr>
<tr><td>set veszely to mine.risk</td><td>Igaz, ha az előtti fúrható fal kifúrása beomlást okozna.</td></tr>
</table>
<p><b>Beomlás:</b> fúrás és belépés után az új mező nyolc szomszédját vizsgáljuk,
az átlósakat is. Ha közülük legalább hat üres, támasz nélküli mező, az egész bánya beomlik,
a robot megsemmisül, a program hibával leáll. A támasz a saját mezőjét teszi nem üressé,
nincs védőtávolsága. A térképen kívül nincs üres mező. Saját döntésünk szerint az aranyos
mező nem üres; az üres kezdőmező viszont annak számít, amíg nincs rajta támasz.
Sima mozgás, fordulás és érzékelés nem indít beomlást.</p>
<p><b>Energia:</b> minden robotművelet saját, menthető költséget kap, a szenzorok és a
lekérdezések is. Egy lépés egy mezőre, egy fordulás egy bal negyedfordulatra vonatkozik;
így a turn by 3 háromszoros költség. A fúrás ára tartalmazza a belépést.
A kapacitás 1–100000, egy műveleti költség 0–1000 lehet. A változó-, lista- és
vezérlési műveletek, valamint a print nem fogyasztanak robotenergiát.
Saját alapértékek: lépés és fordulás 1, aranygyűjtés 3, fúrás 10, támasz 5;
isThere, scan, safe, hasGold, risk 1; charge, energy és supports lekérdezés 0.</p>
<p>A cél és a paraméter ellenőrzése után, a művelet előtt fizetjük a költséget.
Ha ez 0-ra vagy az alá csökkentené az energiát, az akku lemerül (kijelzése 0),
a lemerítő művelet már nem hajtódik végre. Többmezős mozgásnál és többnegyedes
fordulásnál az addig teljesített részek megmaradnak. Tölteni csak még működő robotot lehet.
A töltés indításának költségét a feltöltés előtt fizetjük ki.</p>
<p>A safe és risk kizárólag a beomlást jelzi előre, az energiát nem ellenőrzi.
A safe és hasGold nem fúrható célon hamis. A lekérdezések a bányát nem módosítják,
de saját energiaköltségük van. A térkép kirajzolása nem fogyaszt energiát.</p>
<p>A <b>Blokkok → Új blokk → Bányászat</b> menüben a fúrás, támasz és töltés választható;
az érzékelők a <b>set</b> értékblokk választójában találhatók.
A <b>Bánya</b> fül kézi gombjai ugyanazt a robotmodellt használják. Kézi művelet
megszakítja a program futását, és nem kerül annak naplójába. A térkép alatt látszik
az energia és a lerakott támaszok száma. A töltő kék keretet kap a térképen,
a kamerában kék akkumulátor jelöli. A Töltés gombbal vagy mine.charge paranccsal használható.</p>
<p>Hibák: E_MINING_DISABLED, E_NOT_DRILLABLE, E_NOT_CHARGER, E_NO_ENERGY,
E_ALREADY_SUPPORTED, E_COLLAPSE. Hibás cél/paraméter esetén nincs fogyasztás.
Lemerüléskor és beomláskor a teljes alkalmazás bezárul, 1-es hibakóddal.
A programfutás naplója előtte lezárul; a kézi művelet továbbra sem kerül a program naplójába.
A nem mentett kódról és kiinduló pályáról külön helyreállítási másolat készül.
Újraindítás után a … menü <b>Legutóbbi helyreállítás megnyitása</b> pontja tölti vissza.
A fúrás, támasz és töltés eredménye a naplóban az energia;
beomláskor a <code>collapsed=sor:oszlop</code> a kiváltó fúrás 1-től számozott helyét jelöli.
A program hibával történő befejezése EOR-ral zárul, a kézi megszakítás EOR nélkül marad.</p>
'''

FILES_HELP = '''
<p>A fejléc … menüjében és a Napló fülön a <b>Naplófájl kiválasztása…</b> gombbal
választhatsz kimeneti fájlt. A választás önmagában nem írja felül: az új futás kezdetén
ürül. Nyomkövetés közben minden végrehajtott sor rögtön lemezre kerül. Futás alatt a hely nem cserélhető.</p>
<p>A bemenet és a kimenet nem lehet azonos. Az energiaköltségek és térképmódosítások is
mentetlen változásnak számítanak; bezáráskor vagy másik pálya betöltésekor mentésre figyelmeztetünk.</p>
<p>A bányászati mód fájlja egy <code>!minescript2</code> fejlécet tárol a kapacitással és a 13 műveleti költséggel.
A régi fájlformátum változatlanul beolvasható és menthető; bányászati mód nélkül a mine.* műveletek hibát jeleznek.</p>
<p>Végzetes bányahibánál a mentetlen program az alkalmazás helyi adatmappájának recovery
alkönyvtárába kerül, külön fájlba. Az eredeti bemenetet nem írjuk felül.
Újraindítás után a … menü <b>Legutóbbi helyreállítás megnyitása</b> pontjával folytathatod a szerkesztést.
Ha a másolat mentése lemezhiba miatt nem sikerül, azt a hibakimenet jelzi; az alkalmazás ekkor is kilép.</p>
'''

LIST_EXAMPLE = ('list.new adatok\nlist.append adatok 7\nlist.append adatok 9\n'
                'set elso to list.get adatok 0\nset n to list.length adatok\n'
                'list.set adatok 1 10\nprint elso\nprint n\nprint adatok\n')
