# Követelménymátrix és végrehajtási terv

Elsődleges forrás: `Robotszimulátor.pdf`, Dusza 2026/2027 I. forduló, 19 oldal.
A dokumentum teljes szövege és a 7–10. oldal blokkábrái feldolgozva.
Az aktuális, pontonkénti vizsgálat és a még hiányzó beadandók: [PDF-audit](pdf-audit.md).

| Előírás (PDF-oldal) | Megvalósítás | Ellenőrzés |
| --- | --- | --- |
| Bemenet, 1–15 méret, minden térképszimbólum (1–2) | core/maze.py | test_robot.py |
| Normál és -q indítás (1) | main.py, services/application_controller.py | test_quiet_mode.py |
| Teljes EBNF, 0–100 literál, ASCII azonosító, tiltott nevek (3–4) | core/lexer.py, parser.py, ast_nodes.py | test_parser.py |
| Változó behúzásszélesség, else társítás, üres törzs (3–4, 10) | core/parser.py | test_parser.py |
| Szigorú típusok, létrehozás sikeres set után (5) | core/runtime.py, interpreter.py | test_interpreter.py, test_errors.py |
| Balról jobbra azonnali operandusellenőrzés, nincs rövidzár (5) | core/runtime.py | test_errors.py |
| Robot API, köztes mezők, balra fordulás, térképszél (6) | core/robot.py | test_robot.py |
| Mind a hét futásidejű hiba, első hiba (6) | core/errors.py, interpreter.py | test_errors.py |
| Betöltés, két kódnézet, lassított és léptetett futás (7) | gui/main_window.py, services/execution_controller.py | test_gui.py |
| AST-t módosító blokkok, mezők, menük (7–9) | core/editor.py, gui/block_editor.py, block_widgets.py | test_editor.py, test_gui.py |
| Listából választható értékek megengedettek; új nevek és nem lineáris építés megmarad (8–10, 18) | gui/value_choice.py, block_widgets.py | test_block_choices.py: a teljes bemutatóprogram valódi Qt-blokkablakokkal |
| Közös használati útmutató és szintaxis, helyzetfüggő segítség | gui/syntax_help.py, block_widgets.py | test_syntax_help.py, test_block_choices.py |
| Kiegészítő szöveges editor, kétirányú szinkron, félkész szöveg és közös visszavonás | gui/source_view.py, main_window.py | test_text_editor.py |
| Beszúrás elé/mögé/törzsbe/else ágba, nem lineáris építés (8, 18) | core/editor.py, gui/block_editor.py | test_video.py |
| Max. három vezérlőszint, teljes részfa törlése (10) | core/parser.py, editor.py | test_editor.py |
| Futásonként felülírás, élő napló, while/else sorok (11–12) | core/logger.py, interpreter.py | test_logging.py |
| Félbehagyott nyomkövetés: végrehajtott sorok, EOR nélkül (szervezői pontosítás) | core/interpreter.py, services/execution_controller.py | test_logging.py, test_gui.py, test_game_view.py |
| Naplófájl hibájánál szabályos leállás, következő futás indítható | core/logger.py, services/execution_controller.py | test_io_failures.py |
| Mentési hiba nem írja felül a korábbi bemenetet | services/file_store.py, gui/main_window.py | test_io_failures.py |
| Új kimeneti sorok és megváltozott változócellák frissítése | gui/output_view.py, main_window.py | test_ui_updates.py |
| Kímélő grafika változatlan robotmodellel és naplóval | gui/game_view.py, appearance.py | test_camera.py |
| Hivatalos naplópélda, API-értékek és hibák formátuma (11–12) | core/logger.py, interpreter.py | test_logging.py, test_errors.py |
| Üres program, EOR, 1000/1001 határ (12) | core/interpreter.py | test_instruction_limit.py |
| Felfedezés, szenzor mellékhatás nélkül, aranyszámláló (12–13) | core/robot.py, gui/maze_widget.py | test_robot.py, test_gui.py |
| Kiegészítő belső nézet, közös állapot, megmaradó térkép és szerkesztők | gui/game_view.py, game_workspace.py, raycast.py, main_window.py | test_game_view.py |
| Kézi irányítás megszakít, nem naplóz (13) | services/execution_controller.py | test_gui.py, test_video.py |
| Build, AI-dokumentáció, forrás + bináris (13–16) | build.bat, build.md, ai.md, tools/package_project.py | Windows-build és EXE-integráció |
| results.zip gyökérbeli output fájlok (14–15) | tools/run_batch.py | test_quiet_mode.py |
| Bemutató összes művelete (17–19) | examples/, docs/video_checklist.md | test_video.py, test_gui.py |
| Magyar felület, sötét téma, átméretezés | gui/, docs/design.md | Qt-képernyőképek és GUI-tesztek |
| design.md szerinti natív megjelenés, tárolt szín, csökkentett kameramozgás | gui/theme.py, appearance.py, game_workspace.py | test_design.py |
| Alapértelmezett játéknézet; mozgatható, méretezhető, elrejthető panelek | gui/workspace_panel.py, game_workspace.py | test_workspace.py |
| Áttetsző panelek, natív háttérelmosás, éles paneltartalom | gui/glass.py, game_view.py, workspace_panel.py | test_glass.py |
| Arányos panelek, DPI-t követő felület és egyszerűsített blokkvezérlés | gui/game_workspace.py, main_window.py, block_editor.py | test_responsive.py, test_design.py, capture_responsive.py |
| Felül középen megjelenő passzív értesítések; háttér nélküli fejléc | gui/notifications.py, workspace_panel.py, main_window.py | test_notifications.py, capture_notifications.py |

## Utólag kapott szervezői pontosítás

Az interpreter és az üzleti logika Pythonban működik, a felület natív PySide6.
A program nem indít böngészőt vagy más külön alkalmazást. A Ctrl+L a saját
Napló fülre vált; a napló másolása is az alkalmazáson belül történik.
Ez az új, külön alkalmazást tiltó előírást követi a korábbi külső naplómegnyitás
helyett. A naplófájl formátuma és lépésenkénti írása változatlan.

## Döntések és bizonytalanságok

- A PDF 9. oldalának utolsó bekezdése és a 10. oldal folytatása kifejezetten
  megengedi a változók és true/false értékek listából választását. A listák minden
  0–100-as literált, logikai értéket és a programban előforduló nevet kínálják;
  a még nem létrehozott név szabadon beírható a 8. és 18. oldal előírása szerint.
  A szenzor 0/1/2 és a fordulás irányainak magyarázata csak választási segítség.
  Az `isThere 3`, `if 1`, `not 100` és más nyelvtanilag érvényes esetek továbbra is
  szerkeszthetők, mert a PDF 5–6. oldala futásidejű típus- és paraméterellenőrzést ír elő.
  A vizsgálat a teljes, helyben elérhető 19 oldalas PDF szövegét és a blokkábrákat használta.

- Az `else` az `if`-fel azonos behúzáson van. A 4. oldal „az if törzsével” mondata
  ellentmond a 3., 11., 17. oldal példáinak és a 10. oldal kifejezett szabályának;
  az utóbbi, egymással összhangban lévő forrásokat követjük.
- A `block = { command }` miatt az üres if/else/while törzs érvényes.
  A 10. oldal szemléltető `while` sora hiányos; a valódi nyelvtan szerint feltétel kell.
- A literálok 0–100 közöttiek. Számítás eredménye lehet negatív vagy 100 fölötti;
  a PDF nem rögzít egészszám-túlcsordulást, ezért Python egész számokat használunk.
  A CPython int→szöveg konverziójának számjegykorlátját pontos Decimal-konverzió
  hidalja át, a globális Python-biztonsági beállítás megváltoztatása nélkül.
- Ütközéskor a robot az utolsó sikeresen elért mezőn marad, a köztes mezők felfedezettek.
  Ez a 6. oldali „soron következő lépésnél” megfogalmazást követi.
- A csapat által 2026. november 7-én továbbított szervezői pontosítás szerint a napló
  a végrehajtással együtt, soronként azonnal az output fájlba íródik. Félbehagyott
  nyomkövetésnél a végrehajtott sorok maradnak meg, **EOR nélkül**. Ez felülírja
  a korábbi, megszakításkor is EOR-t író értelmezést. A Leállítás, kézi irányítás,
  Alaphelyzet, bemenetváltás és bezárás ezért csak lezárja a fájlt, nem ír zárójelölőt.
  A Szünet/Folytatás ugyanazt a naplót folytatja; új futáskor a fájl felülíródik.
  Normál befejezés és futásidejű hiba továbbra is EOR-ral zárul, a limit külön jelölőt kap.
  A kézi műveletek maguk soha nem kapnak naplóbejegyzést.
- A fájlban LF sorvéget, UTF-8 kódolást és az utolsó sor után is sortörést használunk.
- Az alapértelmezett nézet a Blokkok fül, a PDF 7. és 18. oldalán előírt vizuális
  blokkos szerkesztéssel. A Kód fül ugyanannak a programnak a szöveges szerkesztője.
  A blokkos módosítások azonnal frissítik a forrást és újraszámozzák a sorokat;
  a szöveges változatból csak sikeres parse után frissül a blokkmodell.
  Hibás szöveg is menthető és újranyitható, de nem futtatható. Ilyenkor a blokkos mód
  le van tiltva, így nem lehet a legutóbbi érvényes AST-t véletlenül futtatni vagy szerkeszteni.
  Mindkét nézet módosításai a szöveges editor közös visszavonási előzményébe kerülnek.
  A későbbi egyszerűsítés eltávolította a blokkfa alatti ismételt forráselőnézetet;
  a PDF 7. oldalán kért két nézet továbbra is a Blokkok és Kód fülön érhető el.
  A nyomkövetés mindkét nézetben kiemeli a feldolgozandó sort. A módosítás, törlés
  és az összes beszúrási pozíció továbbra is rendelkezésre áll.
  A nyomkövetés nem vált át másik szerkesztési módra. Az F1/F2 közös súgó a teljes
  nyelvet és a használatot leírja, másolható példákkal; a súgó nem módosítja a futás állapotát.
- A játéknézet kiegészítő megjelenítés. Ugyanazok a szerkesztőwidgetek kerülnek
  a kamera fölötti panelekbe; nincs második program, robot vagy futtatómotor.
  A felülnézeti térkép mindvégig mutatja a robotot, az irányt és a felfedezettséget.
  A kamera rajzolása nem hívja az isThere függvényt, így nem tár fel új mezőket.
  A 320 ms-os fordulás és 200 ms-os haladás kizárólag vizuális: a modell és a napló azonnal frissül.
  A billentyűs mozgás ugyanarra a kézi API-ra jut, mint a gombok.
- A játéknézet az alapértelmezett. A panelmozgatás, -méretezés és -elrejtés
  csak a megjelenítést módosítja; a blokkos szerkesztő és minden kötelező funkció
  megmarad. A mindig látható Panelek menü és az F4/F11 gyorsbillentyűk biztosítják
  a visszahozást; elrejtett panel mellett a futás nem áll le.

- A csákány kézi beállítása után a csapat elfogadott póza rögzített PNG-ként
  került a kiadásba. A beállítóeszköz eltávolítva; a pozíció az ablakhoz igazodik.
  Ez kizárólag a megjelenítést érinti, az interpreter és a napló változatlan.

## Motor

A teljesítményjavítás nem módosítja a nyelv korlátait, hibakódjait vagy a napló
formátumát. A fájlpuffer továbbra is minden naplósor után kiürül. Fájlhiba esetén
a futtatás leáll, a felület hibát jelez; a hibakezelő nem pótol EOR-t. A naplófájl
folyamatosan íródik, csak a bemeneti program mentése használ ideiglenes fájlt és cserét.
A Normál grafika változatlan; a választható Kímélő mód kizárólag a megjelenítést érinti.

A Qt-tól független AST-ből explicit végrehajtási verem készül. Egy `step()` egy
forrássort dolgoz fel: a while-fej és a végrehajtott else is önálló lépés. Ugyanezt
hívja a csendes ciklus, a GUI időzítője és a debugger. A naplóbejegyzés a sor
kiértékelésével együtt épül, így hibánál a már feloldott API-adatok megmaradnak.
A feltétel és az operandusok típusellenőrzése futásidejű. A modell soha nem importál Qt-t.

A szerkesztő tranzakcióként módosít egy AST-másolatot, majd serializer/parser
ellenőrzéssel érvényesíti. Hibás név vagy túl mély vezérlőblokk nem változtatja meg
a dokumentumot. Visszavonás és újraalkalmazás teljes dokumentumállapotot őriz.
