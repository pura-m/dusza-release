# Grafikai források

## Gyémántcsákány

- Modell: [Minecraft Diamond-Pickaxe](https://sketchfab.com/3d-models/minecraft-diamond-pickaxe-b1bc7d6a3db246d5b47449ae2b2706fd).
- Alkotó: [Blender3D](https://sketchfab.com/Blender3D).
- Licenc: [Creative Commons Attribution 4.0 International (CC BY 4.0)](https://creativecommons.org/licenses/by/4.0/).
- Átvétel: a csapat által megadott `minecraft_diamond-pickaxe.zip` archívumból.
- Eredeti fájlok: `gui/assets/pickaxe/scene.gltf`, `scene.bin`,
  `textures/Material.009_baseColor.png`, `license.txt`; változatlan tartalommal.
- Feldolgozás: a modellből új kameranézettel és világítással 512×512-es,
  átlátszó PNG készült Blender 5.1.2-ben. A modell geometriája és textúrája nem változott.
  A referencia alapján a kamera a másik oldalra került, a fej balra nyúlik,
  a nyél ferdén lefelé áll. A renderben a textúramintavétel legközelebbi szomszédos,
  az anyag matt, tükrös csillanás nélkül; az eredeti glTF-fájl változatlan maradt.
  Az oldalfordítás a kamera helyi függőleges tengelye körül 55°, a korábbi nézethez
  képest további 15° képsíkbeli dőléssel. A kamera perspektivikus, 50 mm-es objektívvel
  és 36 mm-es érzékelővel: az oldallapok és a térbeli rövidülés a modellből készülnek.
- Származékos kép: `gui/assets/pickaxe/first_person.png`, ugyanilyen CC BY 4.0 licenccel.
  A fogás a képernyő alá esik, így a referencia szerint külön alkar és kesztyű nem látható.
- Megismételhető renderelés: `tools/render_pickaxe.py`; leírás a [build.md](../build.md) fájlban.
- A kézi csákánybeállító a változatlan eredeti geometriából és textúrából készít
  egyéni szögű, 512×512-es natív QPainter-képeket. A futás közbeni származékos
  képekre is a fenti CC BY 4.0 licenc vonatkozik. A gyári szögnél az eredeti
  Blender-render marad; az egyéni kép csak a memóriabeli gyorsítótárba kerül.

Az eredeti archívum által kért forrásmegjelölés:

> This work is based on "Minecraft Diamond-Pickaxe" (https://sketchfab.com/3d-models/minecraft-diamond-pickaxe-b1bc7d6a3db246d5b47449ae2b2706fd) by Blender3D (https://sketchfab.com/Blender3D) licensed under CC-BY-4.0 (http://creativecommons.org/licenses/by/4.0/)

## További elemek

- Robotikon: a csapat által átadott `RobotNbg.png`, a csomagban `gui/assets/robot.png`.
  Eredeti képfájl, változtatás nélkül.
- Kőfal és arany: a `gui/game_view.py` által rajzolt grafika.
- Montserrat: [Google Fonts gyűjtemény](https://github.com/google/fonts/tree/main/ofl/montserrat),
  SIL Open Font License; a betűfájl és az OFL-licenc a `gui/assets/fonts/` mappában van.
