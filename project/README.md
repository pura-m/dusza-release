# MineScript IDE és robotszimulátor

## A csomag tartalma

- `bin/robot.exe`: önálló Windows-alkalmazás, beépített Python- és Qt-futtatókörnyezettel.
- `forras/`: teljes fejlesztői projekt, forráskód, tesztek, példák, dokumentáció,
  grafikai állományok és licencek, telepítési és összeállítási segédprogramok.
- `build.md`: a használt környezet és az újrafordítás lépései.
- `ai.md`: a mesterséges intelligencia használatának leírása.

## Indítás

Bontsd ki a teljes ZIP-et. A `bin/robot.exe` dupla kattintással, Python telepítése
nélkül indítható. PowerShellben, a kibontott csomag gyökeréből:

```powershell
.\bin\robot.exe forras\examples\input_video.txt output_video.txt
.\bin\robot.exe -q forras\examples\input_001.txt output_001.txt
```

Az első parancs az IDE-t nyitja meg; a második csendes módban végrehajtja a
programot, kiírja a naplót, majd kilép. A felület használatát az alkalmazás Súgója
és a `forras/README.md` ismerteti.

## Újrafordítás

A `forras` mappában futtasd az `install.bat`, majd a `build.bat` fájlt.
Az eredmény `forras/dist/robot.exe`. Részletek: [build.md](build.md).
A teljes fejlesztői mappa saját dokumentációt is tartalmaz; a kötelező build- és
MI-leírás az áttekinthetőség kedvéért a ZIP gyökerében is megtalálható.

A bemutatóvideó (`bemutato.mp4`) és a hivatalos tesztkimenetek (`results.zip`)
külön beadandók, nem részei ennek a programcsomagnak.
