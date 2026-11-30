# Grafikai források

## Gyémántcsákány

- Modell: [Minecraft Diamond-Pickaxe](https://sketchfab.com/3d-models/minecraft-diamond-pickaxe-b1bc7d6a3db246d5b47449ae2b2706fd).
- Alkotó: [Blender3D](https://sketchfab.com/Blender3D).
- Licenc: [Creative Commons Attribution 4.0 International (CC BY 4.0)](https://creativecommons.org/licenses/by/4.0/).
- Átvétel: a csapat által megadott `minecraft_diamond-pickaxe.zip` archívumból.
- Eredeti fájlok: `gui/assets/pickaxe/scene.gltf`, `scene.bin`,
  `textures/Material.009_baseColor.png`, `license.txt`; változatlan tartalommal.
- Feldolgozás: a végleges, átlátszó 512×512-es kép a csapat által kézzel
  elfogadott pózból készült natív Python/QPainter rendereléssel. Oldalfordítás:
  68,7°, billentés: 37,5°, dőlés: −7,1°. A perspektíva 50 mm / 36 mm;
  a geometria és az eredeti textúra változatlan, a világítás matt.
- Származékos kép: `gui/assets/pickaxe/first_person.png`, ugyanilyen CC BY 4.0 licenccel.
  A fogás a képernyő alá esik; külön alkar és kesztyű nem látható.
- Megismételhető renderelés a forrásmappából:
  `.\.venv\Scripts\python.exe tools\render_pickaxe.py`. A meglévő PySide6-ot használja;
  Blender telepítése nem szükséges.
  Az alkalmazás csak a kész PNG-t használja, a kézi beállító már nem része a kiadásnak.

Az eredeti archívum által kért forrásmegjelölés:

> This work is based on "Minecraft Diamond-Pickaxe" (https://sketchfab.com/3d-models/minecraft-diamond-pickaxe-b1bc7d6a3db246d5b47449ae2b2706fd) by Blender3D (https://sketchfab.com/Blender3D) licensed under CC-BY-4.0 (http://creativecommons.org/licenses/by/4.0/)

## További elemek

- Robotikon: a csapat által átadott `RobotNbg.png`, a csomagban `gui/assets/robot.png`.
  Eredeti képfájl, változtatás nélkül.
- Kőfal és arany: a `gui/game_view.py` által rajzolt grafika.
- Montserrat: [Google Fonts gyűjtemény](https://github.com/google/fonts/tree/main/ofl/montserrat),
  SIL Open Font License; a betűfájl és az OFL-licenc a `gui/assets/fonts/` mappában van.
