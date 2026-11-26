# Fordítási környezet és összeállítás

## Használt környezet

| Összetevő | Ellenőrzött verzió |
| --- | --- |
| Operációs rendszer | Windows 11, 10.0.26300, 64 bit |
| Python | CPython 3.12.10, 64 bit |
| Grafikus felület | PySide6 6.12.0 |
| Tesztelés | pytest 9.2.0 |
| Csomagoló | PyInstaller 6.22.3 |
| Fejlesztői eszközök | OpenAI Codex, PowerShell, Git, helyi Python virtuális környezet |

A függőségek verzióit a `requirements.txt` és `requirements-dev.txt` rögzíti.
A forrás Python 3.11+ szintaxist használ; a tesztelt verzió 3.12.10.
Az interpreter Pythonban, a grafikus felület natív PySide6-tal készült.
A program nem indít böngészőt vagy webnézetet.

## A beadandó felépítése és indítása

```text
project.zip
├── README.md         rövid indítási útmutató
├── build.md          ez a dokumentum
├── ai.md             MI-használati leírás
├── bin/
│   └── robot.exe     önálló, 64 bites Windows-alkalmazás
└── forras/           teljes fejlesztői projekt
    ├── main.py
    ├── core/         interpreter és robotmodell
    ├── gui/          felület, grafikai állományok és licencek
    ├── services/     futtatás, naplózás és fájlműveletek
    ├── tests/        automatizált tesztek
    ├── tools/        ellenőrzés és csomagolás
    ├── examples/     mintabemenetek
    ├── docs/         használat, követelmények és ellenőrzések
    └── ...           függőségek, BAT-fájlok és saját dokumentáció
```

Bontsd ki a teljes ZIP-et. A `bin/robot.exe` Python telepítése nélkül futtatható,
dupla kattintással vagy a kibontott csomag gyökeréből:

```powershell
.\bin\robot.exe forras\examples\input_video.txt output_video.txt
.\bin\robot.exe -q forras\examples\input_001.txt output_001.txt
```

## Újrafordítás forrásból

Az alábbi parancsokat **a forrásmappában** kell kiadni: a repóban ez a
`dusza-release`, a kibontott beadandóban pedig a `forras` mappa.
Telepített 64 bites Python és a függőségek első letöltéséhez internet szükséges.

```powershell
.\install.bat --no-pause
.\build.bat
```

Az `install.bat` létrehozza a `.venv` környezetet és telepíti a függőségeket.
A `build.bat` futtatja a teljes tesztkészletet, majd elkészíti a `dist/robot.exe`
fájlt. Sikertelen teszt vagy fordítás esetén hibakóddal leáll. A pontos buildparancs:

```powershell
.\.venv\Scripts\python.exe -m PyInstaller --noconfirm --clean --onefile --console --name robot --add-data "gui/styles.qss;gui" --add-data "gui/assets;gui/assets" --add-data "examples;examples" main.py
```

Az EXE tartalmazza a Python- és Qt-futtatókörnyezetet, a stíluslapot,
a grafikai állományokat, a betűkészletet és a példákat. Futás közben nincs
letöltés vagy modellrenderelés. Az egyfájlos csomag induláskor ideiglenes
mappába bontja ki a szükséges állományokat; konzolablak is megjelenhet.
A `-q` mód nem indít GUI-t. A `run.bat` a Python-forrást indítja.

## Ellenőrzés és újracsomagolás

Szintén a forrásmappából, az EXE újrafordítása után:

```powershell
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe tools\check_exe.py
.\.venv\Scripts\python.exe tools\check_exe_gui.py
.\.venv\Scripts\python.exe tools\package_project.py
```

Az utolsó parancs eredménye `dist/project.zip`, a fent bemutatott szerkezettel.
A Git-adatbázis, virtuális környezet, buildmaradványok, gyorsítótárak,
ideiglenes képek és futási naplók nem kerülnek a csomagba.
A forrás teljes dokumentációja megmarad, a `build.md` és `ai.md` másolata
az előírás szerint a ZIP gyökerében is megtalálható.

A részletes ellenőrzési jegyzőkönyv a forrás `docs/verification.md` fájlja;
a PDF szerinti vizsgálat a `docs/pdf-audit.md`. A tesztek elkülönített
Qt-beállításokat használnak. A Windows EXE GUI-próbája külön, nem látható
asztalon indul és szabályos ablakbezárással ér véget.

## Hivatalos tesztbemenetek

Az `input.7z` kitömörítése után a forrásmappából:

```powershell
.\.venv\Scripts\python.exe tools\run_batch.py C:\verseny\bemenetek --zip results.zip
```

A segéd ugyanazt a Python-motort használja, mint a `-q` mód, és a kimeneteket
`output_001.txt`, `output_002.txt` stb. néven a ZIP gyökerébe írja. A kész EXE
külön futtatásához az `--exe` kapcsolónak a bináris elérési útját kell megadni.
A `results.zip` és a `bemutato.mp4` külön beadandó; a videó forgatókönyve a
`docs/video_checklist.md` fájlban található a forrásmappán belül.
