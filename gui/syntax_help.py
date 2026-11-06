"""Kereshető, a szerkesztő mellett nyitva tartható MineScript-referencia."""
from dataclasses import dataclass
from html import escape, unescape
import re
import unicodedata

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QApplication, QDialog, QHBoxLayout, QLabel, QLineEdit, QListWidget,
    QListWidgetItem, QPushButton, QSplitter, QTextBrowser, QVBoxLayout,
)


from gui.appearance import dialog_heading
from gui.theme import Theme


@dataclass(frozen=True)
class Topic:
    title: str
    body: str
    example: str = ''


def table(*rows: tuple[str, str]) -> str:
    return '<table cellspacing="0" cellpadding="7">' + ''.join(
        f'<tr><td><code>{escape(left)}</code></td><td>{escape(right)}</td></tr>'
        for left, right in rows
    ) + '</table>'


TOPICS = (
    Topic('Gyors áttekintés', '''
        <p>A MineScript soronként végrehajtott robotprogram. A <b>Blokkok</b> és a
        <b>Kód</b> fül ugyanazt a programot szerkeszti. F5: futtatás; F6: nyomkövetés;
        F10: egy sor. Minden új futás az eredeti térképről, üres változólistával indul.</p>
        <p>Az alábbi mintákban <code>v</code> egyetlen értéket vagy változónevet,
        <code>nev</code> változónevet jelöl. Ezek helyére írd a saját értékeidet.</p>''' + table(
            ('step forward v', 'Előrelépés v mezővel.'),
            ('turn by v', 'v negyedfordulat balra.'),
            ('mine here', 'Arany bányászása az aktuális mezőn.'),
            ('print v', 'Egész vagy logikai érték kiírása.'),
            ('set nev to kifejezes', 'Változó létrehozása vagy módosítása.'),
            ('set nev to isThere v', 'Az előttünk lévő mező vizsgálata.'),
            ('if v / else', 'Elágazás; az else elhagyható.'),
            ('while v', 'Ismétlés, amíg a logikai feltétel igaz.'),
        ) + '<p>A másolható példák önálló programok. A súgó nem futtatja őket; '
        'a kívánt kódot a Kód fülön illesztheted be.</p>',
        'set darab to 2\nset osszeg to darab + 3\nprint osszeg\n'),
    Topic('Értékek és változónevek', '''
        <p><b>simpleval</b>: egyetlen token; 0–100 közötti egész számliterál,
        <code>true</code>, <code>false</code> vagy változónév.
        A kiszámított egész lehet negatív vagy 100-nál nagyobb is.</p>
        <p>Két típus van: egész és logikai. Nincs köztük automatikus átalakítás;
        a <code>true</code> nem azonos az 1-gyel. Nincs szöveges típus, tizedes tört
        vagy negatív számliterál; negatív számot kivonással számolj.</p>
        <p>A név angol betűvel kezdődjön; utána angol betű és számjegy szerepelhet:
        <code>arany</code>, <code>Arany2</code>. Aláhúzás, ékezet és kezdő számjegy
        nem megengedett. <code>arany</code> és <code>Arany</code> külön változó.</p>
        <p>A kulcsszavakat pontosan így írd; változónévként semmilyen kis-/nagybetűs
        változatuk nem használható:</p>
        <p><code>and by else false forward here if isThere mine not or print set
        step to true turn while</code></p>''',
        'set minusz to 0 - 1\nset nagy to 100 + 1\nset kesz to true\nprint minusz\nprint nagy\nprint kesz\n'),
    Topic('Sorok és behúzás', '''
        <p>Egy sor egy utasítás. A tokenek között <b>pontosan egy szóköz</b> legyen;
        a sor végére ne írj szóközt, pontosvesszőt vagy kettőspontot.
        Nincsenek megjegyzések: a <code>#</code> és <code>//</code> sem kommentjel.</p>
        <p>A programon belül nincs üres sor. Az üres program és a program végén
        egyetlen sortörés megengedett. A legkülső sorok behúzás nélkül kezdődnek.</p>
        <p>A törzs sorait szóközökkel húzd beljebb. Egy blokkon belül azonos legyen
        a behúzás, másik blokkban eltérhet. Az <code>else</code> a hozzá tartozó
        <code>if</code> sorával azonos behúzáson áll. A behúzás csökkenése lezárja a törzset.
        Legfeljebb három if/while vezérlőblokk ágyazható egymásba; a törzs lehet üres is.</p>
        <p>A szerkesztőben Tab: két szóköz; Shift+Tab: behúzás csökkentése.
        Enter: automatikus behúzás. A forrásban tabulátor nem lehet.
        Ctrl+Z / Ctrl+Y: közös visszavonás / újraalkalmazás.</p>''',
        'if true\n  if false\n    print 0\n  else\n    print 1\nprint 2\n'),
    Topic('set — értékadás', '''
        <p><code>set nev to kifejezes</code></p>
        <p>Az első sikeres értékadás létrehozza a változót és rögzíti a típusát.
        Később csak azonos típusú értéket kaphat. A változó a teljes futás végéig él,
        a blokkon kívül is elérhető, ha az értékadás ténylegesen végrehajtódott.
        Külön deklaráció nincs; értékadás előtti olvasás futási hiba.</p>
        <p>A jobb oldal (<b>calculatedval</b>) pontosan az alábbiak egyike:</p>''' + table(
            ('v', 'Egyszerű érték vagy változó.'),
            ('not v', 'Logikai tagadás.'),
            ('isThere v', 'A robot szenzorának lekérdezése.'),
            ('a operator b', 'Egyetlen kétoperandusú művelet.'),
        ) + '''<p>Nincs zárójel, összetett vagy beágyazott kifejezés.
        Az <code>a + b * c</code> több sorban, segédváltozóval írható le.
        A jobb oldal kiértékelése megelőzi az értékadást; hiba esetén a célváltozó
        korábbi értéke megmarad.</p>''',
        'set a to 2\nset b to 3\nset c to 4\nset szorzat to b * c\nset eredmeny to a + szorzat\nprint eredmeny\n'),
    Topic('step forward — mozgás', '''
        <p><code>step forward n</code>: n mező előre a robot aktuális irányában.
        Az n nemnegatív egész érték vagy ilyen változó. A 0 nem mozdítja el a robotot.</p>
        <p>A köztes mezőket is érinti és felfedezi. Az aranyra rá lehet lépni,
        de nem gyűjti be automatikusan. Fal vagy térképszél esetén az utolsó szabad
        mezőn megáll, és a program <code>E_BEDROCK_HIT</code> hibával befejeződik.</p>
        <p>Az alábbi példa csak akkor lép egyet, ha nincs előtte fal.</p>''',
        'set fal to isThere 1\nset szabad to not fal\nif szabad\n  step forward 1\n'),
    Topic('turn by — fordulás', '''
        <p><code>turn by n</code>: n negyedfordulat <b>balra</b>, az óramutató
        járásával ellentétesen. Az n nemnegatív egész érték vagy ilyen változó.</p>''' + table(
            ('turn by 0', 'Nincs fordulás.'), ('turn by 1', '90° balra.'),
            ('turn by 2', '180°, hátrafordulás.'), ('turn by 3', '90° jobbra.'),
            ('turn by 4', 'Teljes fordulat, az eredeti irány marad.'),
        ) + '<p>A nagyobb értékeknél a néggyel osztás maradéka adja a végső irányt.</p>',
        'turn by 1\nturn by 3\n'),
    Topic('mine here — bányászás', '''
        <p><code>mine here</code>: az aranyat azon a mezőn gyűjti be, ahol a robot áll.
        Nincs paramétere. A mező üressé válik, az aranyszámláló eggyel nő.</p>
        <p>Arany nélküli vagy már kibányászott mezőn <code>E_NO_GOLD</code> hibát ad.
        Az <code>isThere 2</code> az előttünk lévő mezőt nézi, ezért előbb lépj rá.</p>''',
        'set arany to isThere 2\nif arany\n  step forward 1\n  mine here\n'),
    Topic('isThere — szenzor', '''
        <p><code>set eredmeny to isThere fajta</code>: logikai értéket ad arról,
        hogy közvetlenül a robot előtt a megadott fajta található-e.</p>''' + table(
            ('0', 'Üres kamra.'), ('1', 'Fal, beleértve a térképen kívüli mezőt.'),
            ('2', 'Aranyrög.'),
        ) + '''<p>A paraméter csak a 0, 1, 2 valamelyike vagy ilyen értékű egész változó
        lehet; más érték vagy logikai típus <code>E_BAD_ARG</code> hibát okoz.
        A lekérdezés felfedezi a térképen belüli vizsgált mezőt.</p>
        <p>A névben nagy T van: <code>isThere</code>. Csak a set jobb oldalán
        használható, önálló utasításként és közvetlen if-feltételként nem.</p>''',
        'set fajta to 2\nset arany to isThere fajta\nprint arany\n'),
    Topic('print — kiírás', '''
        <p><code>print v</code>: egy egész vagy logikai értéket ír a konzolra,
        és az API-hívás bekerül a naplóba. Logikai értéknél <code>true</code> vagy
        <code>false</code> jelenik meg.</p>
        <p>Csak egyetlen érték vagy változónév adható meg. Kifejezést előbb set-tel
        számolj ki. Idézőjeles szöveg és több paraméter nem támogatott.</p>''',
        'print 42\nprint true\nset eredmeny to 6 * 7\nprint eredmeny\n'),
    Topic('if / else — elágazás', '''
        <p><code>if feltetel</code>: true esetén a behúzott törzs fut,
        false esetén az opcionális else ág. Az <code>else</code> külön sor, paraméter
        nélkül, az if-fel azonos behúzáson. Önálló else és elif nincs.</p>
        <p>A feltétel egyetlen logikai érték vagy logikai változó; az egész 0/1 sem
        megfelelő. Összehasonlítást előbb külön set sorban számolj ki.
        A nem választott ág utasításai nem futnak le.</p>''',
        'set darab to 2\nset eleg to darab >= 2\nif eleg\n  print true\nelse\n  print false\n'),
    Topic('while — ismétlés', '''
        <p><code>while feltetel</code>: a törzs előtt megvizsgálja a logikai
        feltételt; true esetén végrehajtja a törzset, majd újra vizsgálja.
        False esetén a ciklus utáni sorral folytatja.</p>
        <p>A feltétel egyetlen logikai érték vagy változó. A változó nem frissül
        automatikusan: a törzsben új set utasítással számold ki ismét.
        Nincs for, break, continue vagy return utasítás.</p>
        <p>Minden feltételvizsgálat beleszámít az 1000 feldolgozott soros korlátba.
        A példa 0, 1, 2 értéket ír ki, majd leáll.</p>''',
        'set i to 0\nset megy to i < 3\nwhile megy\n  print i\n  set i to i + 1\n  set megy to i < 3\n'),
    Topic('+ - * — aritmetika', table(
        ('a + b', 'Összeadás.'), ('a - b', 'Kivonás.'), ('a * b', 'Szorzás.'),
        ) + '''<p>Mindkét operandus egész, az eredmény egész. Nincs osztás,
        maradékos osztás, hatványozás vagy unáris mínusz. Az eredmény nincs 0–100
        közé korlátozva; ez a határ csak a forrásba írt számliterálokra vonatkozik.</p>
        <p>Minden értékadásban egyetlen művelet szerepelhet, így nincs szükség
        műveleti precedenciára vagy zárójelekre.</p>''',
        'set osszeg to 8 + 2\nset kulonbseg to 2 - 8\nset szorzat to 8 * 2\nprint osszeg\nprint kulonbseg\nprint szorzat\n'),
    Topic('= <> < <= > >= — összehasonlítás', table(
        ('a = b', 'Egyenlő.'), ('a <> b', 'Nem egyenlő.'), ('a < b', 'Kisebb.'),
        ('a <= b', 'Kisebb vagy egyenlő.'), ('a > b', 'Nagyobb.'),
        ('a >= b', 'Nagyobb vagy egyenlő.'),
        ) + '''<p>Az eredmény mindig logikai. Az = és &lt;&gt; két egészre vagy két
        logikai értékre használható; a két típusnak egyeznie kell.
        A többi összehasonlítás csak két egész értékkel működik.</p>
        <p>Egyenlőséghez egy <code>=</code> kell; <code>==</code> és <code>!=</code>
        nem használható. Az értékadás alakja továbbra is <code>set … to …</code>.</p>''',
        'set ugyanaz to 2 = 2\nset elter to true <> false\nset kisebb to 2 < 3\nset legfeljebb to 2 <= 2\nset nagyobb to 3 > 2\nset legalabb to 3 >= 3\nprint ugyanaz\nprint elter\n'),
    Topic('and or not — logika', table(
        ('a and b', 'Igaz, ha mindkettő igaz.'),
        ('a or b', 'Igaz, ha legalább az egyik igaz.'),
        ('not a', 'Az ellenkező logikai érték.'),
        ) + '''<p>Minden operandus logikai, az eredmény is logikai. A kiértékelés
        balról jobbra halad, és minden operandus típusát azonnal ellenőrzi.</p>
        <p>Nincs rövidzáras kiértékelés: az and/or második operandusát akkor is
        beolvassa, ha az első már eldöntené az eredményt. Minden használt változónak
        előzetesen értéket kell kapnia. Hiba esetén a kiértékelés rögtön leáll.</p>''',
        'set a to true\nset b to false\nset mindketto to a and b\nset valamelyik to a or b\nset ellentet to not a\nprint mindketto\nprint valamelyik\nprint ellentet\n'),
    Topic('Hibakódok és javításuk', '''
        <p>A szintaktikai hibát a szerkesztő jelzi; a félkész kód menthető, de nem
        futtatható és nem alakítható blokkokká. Javítás után a Blokkok fül ismét elérhető.</p>
        <p>A következő hibák futás közben ellenőrizhetők. Az első hiba befejezi a programot,
        a hibás sor és a hibakód a naplóba kerül.</p>''' + table(
            ('E_TYPE_MISMATCH', 'Típust váltó értékadás. Használj az eredetivel azonos típust vagy új változót.'),
            ('E_UNINITIALIZED', 'Értékadás előtti olvasás. A használt változó set sora előbb fusson le.'),
            ('E_NON_BOOL_CONDITION', 'Nem logikai if/while-feltétel. Az összehasonlítás eredményét tárold külön változóban.'),
            ('E_BAD_OPERAND', 'Hibás operandustípus. Számoláshoz egész, logikához logikai, =/<> esetén egyező típus kell.'),
            ('E_BEDROCK_HIT', 'Fal vagy térképszél. Lépés előtt ellenőrizd az isThere 1 eredményét.'),
            ('E_NO_GOLD', 'Nincs arany a robot alatt. A bányászás előtt lépj az arany mezőjére.'),
            ('E_BAD_ARG', 'Hibás API-paraméter. Lépés/fordulás: nemnegatív egész; szenzor: egész 0, 1 vagy 2.'),
        )),
    Topic('Futás, korlát és napló', '''
        <p>A futás legfeljebb <b>1000 feldolgozott forrássort</b> hajt végre.
        Az ismételten vizsgált while és a végrehajtott else is egy-egy lépés;
        a többmezős step forward egyetlen sor.</p>
        <p>Ha az 1000. sor után még lenne utasítás, a záró naplósor
        <code>INSTRUCTION_COUNT_LIMIT_EXCEEDED</code>. Pontosan 1000 sorból befejeződő
        program megengedett. Normál befejezés és futási hiba után <code>EOR</code>
        zárja a naplót. A limit után nincs EOR.</p>
        <p>A naplóban az eredeti forrássorszám szerepel; API-hívásnál a hívás neve,
        kiértékelt paramétere, esetleges visszatérési értéke és hibakódja is.
        A print eredménye a Konzol fülön jelenik meg. Ctrl+L: napló megnyitása.</p>
        <p>F8: szünet/folytatás; Shift+F5: leállítás; Ctrl+R: alaphelyzet.
        A kézi vezérlés megszakítja a programot; a kézi műveletek nem naplózódnak.
        A nézetváltás és a súgó megnyitása nem változtatja meg a futást.</p>'''),
    Topic('Teljes példa — aranygyűjtés', '''
        <p>A robot egyenesen halad a következő falig, közben begyűjti az aranyat,
        végül kiírja a begyűjtött darabszámot. Bármely irányban használható;
        a térképszélt falnak tekinti. Nem járja be az egész labirintust.</p>
        <p>A falvizsgálat a ciklus előtt és minden lépés után megtörténik.
        Az aranyat előre érzékeli, majd rálépve kibányássza.</p>''',
        'set count to 0\nset fal to isThere 1\nset megy to not fal\nwhile megy\n'
        '  set arany to isThere 2\n  if arany\n    step forward 1\n    mine here\n'
        '    set count to count + 1\n  else\n    step forward 1\n'
        '  set fal to isThere 1\n  set megy to not fal\nprint count\n'),
)


def searchable(text: str) -> str:
    return ''.join(c for c in unicodedata.normalize('NFKD', text.casefold()) if not unicodedata.combining(c))


class SyntaxHelpDialog(QDialog):
    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.setWindowTitle('MineScript — szintaxissegéd')
        self.resize(940, 650)
        self.setMinimumSize(700, 460)
        self.topic: Topic | None = None
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(16)
        dialog_heading(layout, 'MINE', 'SZINTAXIS', self.close)
        self.search = QLineEdit()
        self.search.setPlaceholderText('Keresés: utasítás, művelet vagy hibakód…')
        self.search.setAccessibleName('Keresés a MineScript szintaxisban')
        self.search.setClearButtonEnabled(True)
        layout.addWidget(self.search)
        split = QSplitter(Qt.Orientation.Horizontal)
        split.setChildrenCollapsible(False)
        self.topics = QListWidget()
        self.topics.setAccessibleName('Szintaxistémák')
        self.topics.setMinimumWidth(210)
        split.addWidget(self.topics)
        self.browser = QTextBrowser()
        self.browser.setAccessibleName('Szintaxis leírása és másolható példa')
        self.browser.document().setDefaultStyleSheet(getattr(parent, 'theme', Theme()).help_css())
        split.addWidget(self.browser)
        split.setSizes([270, 640])
        layout.addWidget(split, 1)
        footer = QHBoxLayout()
        self.count = QLabel()
        self.count.setObjectName('mutedText')
        footer.addWidget(self.count, 1)
        self.copy_button = QPushButton('Példa másolása')
        self.copy_button.clicked.connect(self.copy_example)
        footer.addWidget(self.copy_button)
        layout.addLayout(footer)
        self.search.textChanged.connect(self.filter_topics)
        self.topics.currentItemChanged.connect(self.show_topic)
        self.filter_topics('')

    def filter_topics(self, query: str) -> None:
        selected = self.topic
        words = searchable(query).split()
        self.topics.blockSignals(True)
        self.topics.clear()
        selected_item = None
        for index, topic in enumerate(TOPICS):
            content = searchable(topic.title + ' ' + unescape(re.sub('<[^>]+>', ' ', topic.body)) + ' ' + topic.example)
            if all(word in content for word in words):
                item = QListWidgetItem(topic.title, self.topics)
                item.setToolTip(topic.title)
                item.setData(Qt.ItemDataRole.UserRole, index)
                if topic is selected:
                    selected_item = item
        self.topics.blockSignals(False)
        self.count.setText(f'{self.topics.count()} / {len(TOPICS)} téma')
        self.topics.setCurrentItem(selected_item or self.topics.item(0))
        self.show_topic(self.topics.currentItem())

    def show_topic(self, item: QListWidgetItem | None, _previous=None) -> None:
        self.topic = TOPICS[item.data(Qt.ItemDataRole.UserRole)] if item else None
        self.copy_button.setEnabled(bool(self.topic and self.topic.example))
        self.copy_button.setText('Példa másolása')
        if self.topic is None:
            self.browser.setHtml('<h2>Nincs találat</h2><p>Próbálj másik szót, vagy töröld a keresést.</p>')
            return
        example = '<h3>Másolható példa</h3><pre>' + escape(self.topic.example) + '</pre>' if self.topic.example else ''
        self.browser.setHtml(f'<h2>{escape(self.topic.title)}</h2>{self.topic.body}{example}')

    def copy_example(self) -> None:
        if self.topic and self.topic.example:
            QApplication.clipboard().setText(self.topic.example)
            self.copy_button.setText('Másolva')

    def apply_theme(self, theme: Theme) -> None:
        scroll = self.browser.verticalScrollBar().value()
        self.browser.document().setDefaultStyleSheet(theme.help_css())
        self.show_topic(self.topics.currentItem())
        self.browser.verticalScrollBar().setValue(scroll)
