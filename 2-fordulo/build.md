# A MineScript második fordulós kiadásának összeállítása

## Környezet

A kipróbált rendszer 64 bites Windows 11 Pro (26300-as build), AMD Ryzen 5 PRO 6650U processzorral, integrált Radeon grafikával és 14,8 GiB használható memóriával. A program Python 3.12.10 és PySide6 6.12.0 alatt futott. Az EXE-t a PyInstaller 6.22.3 készíti, a teszteket a pytest 9.2.0 futtatja.

## Indítás forrásból

1. Telepítsd a 64 bites CPython 3.12.10-et a Windowsos Python-indítóval (`py`), vagy tedd a `python` parancsot a PATH-ra.
2. Bontsd ki a `project.zip` fájlt egy írható mappába. Ebben a mappában indítsd el az `install.bat` fájlt. A telepítő létrehozza a helyi `.venv` környezetet, és letölti a requirements fájlokban megadott csomagokat. Ehhez internetkapcsolat szükséges.
3. Indítsd el a `run_round2.bat` fájlt. A 15 × 15-ös pálya nyílik meg, a futás naplója az `output_round2.txt` fájlba kerül. A program offline is használható.

## Windows EXE készítése és indítása

A telepítés után futtasd a `build.bat` fájlt. A sikeres tesztek után létrejön a `dist\robot.exe`. Az EXE külön mappába másolva is fut, és tartalmazza a mintapályákat, a betűkészletet és a grafikát. A futtató gépen nincs szükség Python telepítésére.

Az alábbi PowerShell-parancsok a kicsomagolt könyvtárból futtathatók. Az első megnyitja a grafikus felületet, a második ablak nélkül végrehajtja a támaszos fúrás példáját és elmenti a naplót.

```powershell
.\dist\robot.exe
.\dist\robot.exe -q examples\input_support.txt output_support.txt
```

A teljes tesztkészlet önálló futtatása

```powershell
.\.venv\Scripts\python.exe -m pytest -q
```
