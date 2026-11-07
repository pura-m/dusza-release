# A futtatható program elkészítése és a fejlesztői környezet

Ténylegesen használt környezet, 2026. november 7.:

| Összetevő | Verzió |
| --- | --- |
| Operációs rendszer | Windows 11, 10.0.26300, 64 bit |
| Python | CPython 3.12.10, 64 bit |
| Grafikus felület | PySide6 6.12.0 |
| Tesztelés | pytest 9.2.0 |
| Csomagoló | PyInstaller 6.22.3 |
| Fejlesztés | OpenAI Codex, PowerShell, Git-munkamappa, helyi Python virtuális környezet |

A forrás Python 3.11+ szintaxist használ. A ténylegesen ellenőrzött értelmező
3.12.10; más Python- és Windows-verzión külön ellenőrzés szükséges.

## Telepítés és a futtatható fájl elkészítése

```powershell
.\install.bat --no-pause
.\build.bat
```

Az `install.bat` külön, a futtatható fájl elkészítése nélkül is telepíti az összes függőséget a helyi
`.venv` környezetbe. Dupla kattintással indítva a végén megvár egy billentyűt;
a `--no-pause` kapcsoló parancssori és automatizált használathoz való.
Python 3.11 vagy újabb szükséges; a telepítő a `py`, majd a `python` parancsot keresi.

A `build.bat` szükség esetén létrehozza a virtuális környezetet, telepíti/ellenőrzi
a rögzített függőségeket, futtatja a pytest teszteket, majd elkészíti a futtatható fájlt.
Sikertelen teszt vagy csomagolás esetén hibakóddal leáll. A pontos csomagolási parancs:

```powershell
.\.venv\Scripts\python.exe -m PyInstaller --noconfirm --clean --onefile --console --name robot --add-data "gui/styles.qss;gui" --add-data "gui/assets;gui/assets" --add-data "examples;examples" main.py
```

Eredmény: **`dist/robot.exe`**. A Python-értelmező, Qt-könyvtárak, a stíluslap,
a robotikon, a Montserrat betűkészlet és a mintabemenetek be vannak csomagolva. A `--console` megőrzi a parancssori
hibajelzéseket; a grafikus felület mellett konzolablak is megjelenhet. A `-q` kapcsolóval
indított csendes mód nem tölti be és nem indítja el a PySide6-t, és nem nyit grafikus ablakot.

```powershell
.\dist\robot.exe examples\input_video.txt output_video.txt
.\dist\robot.exe -q examples\input_001.txt output_001.txt
```

Az egyetlen végrehajtható fájlból álló csomag induláskor ideiglenes könyvtárba bontja ki a szükséges állományokat,
ezért az első indulás lassabb lehet. A 200+ bemenetes futáshoz az alapértelmezett
`tools/run_batch.py` egyetlen Python-folyamatot használ; az `--exe` mód a futtatható fájlt
teszteli, minden bemenethez külön folyamatban.

## Ellenőrző parancsok

```powershell
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe tools\check_exe.py
.\.venv\Scripts\python.exe tools\check_exe_gui.py
.\.venv\Scripts\python.exe tools\capture_gui.py
.\.venv\Scripts\python.exe tools\capture_game.py
.\.venv\Scripts\python.exe tools\capture_design.py
```

A grafikus felület tesztjei valódi Qt-felületelemeket és eseményhurkot használnak, ablak nélküli
megjelenítési platformon. A `check_exe_gui.py` kizárólag Windows alatt fut;
elkülönített, nem látható Windows-asztalon indítja a kész EXE-t, megkeresi a
főablakot, és normál bezárási üzenettel ellenőrzi a szabályos kilépést.

A `capture_design.py` a végleges natív felületet négy ablakméretben, mindkét
szerkesztési és megjelenítési módban rögzíti. Külön képet készít a súgóról,
a beállításokról, a nyomkövetésről és a hibaállapotokról. Saját ideiglenes
beállításfájlt használ, így a felhasználó színválasztását nem írja felül.

A Montserrat a `gui/assets/fonts/Montserrat.ttf` helyi fájlból töltődik be
QFontDatabase segítségével; nincs futás közbeni letöltés. A betűkészlet OFL
licence ugyanebben a mappában található. A natív alkalmazás nem használ
webnézetet, HTML-felületet vagy böngészőfolyamatot. A színt és a csökkentett
kameramozgást QSettings tárolja a `MineScript/Native` beállításcsoportban.
A panelpozíciók, méretek, sorrend és láthatóság nézetenként a
`workspace/layoutV1` kulcs alatt találhatók. Az F11 átmeneti elrejtése nem íródik
be ebbe a beállításba. Hibás mentett adatoknál a használható alapelrendezés töltődik be.
A Qt-tesztek külön ideiglenes beállításfájlt használnak, ezért nem módosítják
a felhasználó mentett elrendezését.

A panelek, betűk és vezérlők az ablak logikai méretéhez igazodnak. A Windows
kijelzőméretezését a Qt kezeli, külön DPI-szorzó nincs a panelképletekben.
Az átméretezés, a nagy felbontás és a DPI megismételhető ellenőrzése:

```powershell
.\.venv\Scripts\python.exe tools\capture_responsive.py
.\.venv\Scripts\python.exe tools\capture_responsive.py --dpi 1.5 --output .work/responsive/dpi150
.\.venv\Scripts\python.exe tools\capture_responsive.py --dpi 2 --output .work/responsive/dpi200
```

A segéd offscreen Qt-ablakokat rajzol, elkülönített beállításokkal; PNG-ket és
`geometry.json` jegyzőkönyvet ír. A `QT_SCALE_FACTOR` csak a segéd saját folyamatában
változik, a Windows beállításait nem módosítja. A normál alkalmazás a kijelző
használható területéhez igazított ablakban indul. Részletek: [Qt High DPI](https://doc.qt.io/qt-6/highdpi.html).

A kapcsolható játéknézet szintén PySide6/QPainter alapú, külön motor, OpenGL vagy
további függőség nélkül. A kőfal- és aranygrafikát a program állítja elő;
nincs letöltendő textúracsomag. A kép retro hatású, legfeljebb 560 pixel széles
belső képből méreteződik át, a kezelőfelület teljes ablakfelbontáson marad.

A gyémántcsákány eredeti glTF-modellje, textúrája, licence és a kész 512×512-es,
átlátszó kézbeli PNG a `gui/assets/pickaxe/` mappában van. A build ezeket is az
EXE-be csomagolja. A játék futtatásához és a szokásos buildhez nem kell Blender.
A képet Blender **5.1.2** segítségével rendereltük. Opcionális újrarenderelés:

```powershell
& 'C:\Program Files\Blender Foundation\Blender 5.1\blender.exe' --background --factory-startup --python tools/render_pickaxe.py
```

A parancs a `first_person.png` fájlt készíti újra az eredeti modellből, beállított
kamerával és fényekkel; az eredeti geometriát és textúrát nem módosítja.
A kamera iránya és dőlése, valamint a matt renderanyag a csapat legutóbbi
Minecraft-referenciáját követi. A nyél a jobb alsó képszélen kívülre fut;
a játék nem rajzol külön kesztyűt a csákány elé.
Az oldalnézethez a renderkamera perspektivikus (50 mm / 36 mm), a térbeli
55°-os elfordítás és a további 15°-os dőlés külön quaternion-művelet.
A forrás és a CC BY 4.0 licenc részletei: [grafikai forrásjegyzék](docs/assets.md).
A 95°-os alapértelmezett látómező a Megjelenés ablakban 70–110° között állítható,
a választás QSettings alatt a `camera/fov` kulcsba kerül.

Az üvegpanelek háttérelmosását a meglévő Qt `QGraphicsBlurEffect` végzi egy
külön kameraképen. A három üvegpanel ugyanazt a gyorsítótárazott elmosott képet
használja, saját pozíciójának megfelelő kivágással. Nem szükséges új függőség,
webnézet vagy operációsrendszer-szintű ablakelmosás. A panel tartalma nem kerül
az elmosási effektbe. Az összes panel elrejtésekor nincs elmosásszámítás.
A felső fejléc háttér nélküli, nem kér elmosott képet.

Az értesítési réteg szintén natív QPainter-rajzolás, új függőség nélkül. A
megjelenítési ellenőrzés valós mentéseket és futási eseményeket használ, a példák
munkamásolatán és külön QSettings-fájllal:

```powershell
.\.venv\Scripts\python.exe tools\capture_notifications.py
.\.venv\Scripts\python.exe tools\capture_notifications.py --dpi 1.5
.\.venv\Scripts\python.exe tools\capture_notifications.py --dpi 2
```

Futásonként kilenc PNG kerül a `.work/notifications/dpi100`, `dpi150`, illetve
`dpi200` mappába. A Windows kijelzőbeállításai és a saját programfájlok változatlanok.

## Csákánybeállító

A `pickaxe_tool.bat` a kész EXE-vel nyitja meg a beállítót; EXE nélkül a helyi
Python-forrást indítja. A kibontott beadandócsomagban is használható.

```powershell
.\pickaxe_tool.bat
.\dist\robot.exe --pickaxe-editor
.\.venv\Scripts\python.exe tools\check_exe_gui.py --pickaxe-editor
.\.venv\Scripts\python.exe tools\capture_pickaxe_editor.py
```

A forgatás a mellékelt glTF geometriáját és textúráját használja, Python és
QPainter segítségével. A beállító nem indít külső alkalmazást, nem igényel
Blender-telepítést, webnézetet vagy új csomagot. A gyári szögnél a korábbi PNG,
egyéni forgatásnál gyorsítótárazott natív render jelenik meg. A pozíció és méret
arányszámként tárolódik, így más ablakméreten is követi a nézetet.

A mentett profil QSettings alatt a `pickaxe/profileV1` kulcsba kerül;
az exportált JSON külön megosztható fájl. A Mégse nem menti a próbálgatást.
A képernyőképsegéd külön beállításfájlt használ, és négy PNG-t készít a
`.work/pickaxe/editor` mappába. A `--pickaxe-editor` és `-q` nem használható együtt.

A PDF-feldolgozás fejlesztési segédje opcionális, az alkalmazásnak nem függősége:

```powershell
.\.venv\Scripts\python.exe -m pip install pymupdf
.\.venv\Scripts\python.exe tools\inspect_pdf.py C:\utvonal\Robotszimulátor.pdf
```

## Beadandó összeállítása

```powershell
.\.venv\Scripts\python.exe tools\package_project.py
```

Eredmény: **`dist/project.zip`**. A ZIP gyökerében található a `robot.exe`,
`main.py`, `build.md`, `ai.md`, `design.md`, `README.md` és az összeállítást végző parancsfájlok; mellettük a forrásmodulok,
tesztek, példák, dokumentáció és segédprogramok. A virtuális környezet, a
fejlesztési munkafájlok és a csomagolás gyorsítótára nem kerül a csomagba.

A `results.zip` külön készül a tényleges versenybemenetekből. A videó külön
`bemutato.mp4`, legfeljebb 500 MB; 10 perc programbemutató és 5 perc magyarázat.
A felvételi lépéseket a `docs/video_checklist.md` tartalmazza.

Felhasznált technikai dokumentáció:
[Qt for Python – QTimer](https://doc.qt.io/qtforpython-6/PySide6/QtCore/QTimer.html),
[PyInstaller használat](https://pyinstaller.org/en/stable/usage.html).
