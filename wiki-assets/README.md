# Dungeon Blitz R wiki assets

Corrected SVG artwork generated from the extracted Dungeon Blitz SWF library, organized for static hosting.

- `gear/<class>/<slot>/` — equipment drawings shared by recolored item variants
- `gear-animated/<class>/<slot>/` — the same equipment drawings wrapped in the game's `Loot<slot>` motion keyframes
- `creatures/<family>/` — monsters, pets, mounts and NPC drawings
- `icons/<type>/` — power, rune, talent, charm, material, dye, portrait and UI symbols
- `maps/` — world map drawings
- `manifest.json` — file counts per group

The animated gear keeps the tooltip-accurate Display pose and moves it with keyframes extracted from `Animation_Paladin.swf` (`LootArmor` through `LootShield`), ping-ponged so the preview settles back down instead of jumping. The wiki recolors these SVGs in the browser with the color-swap tables in its game-data JSON, matching how the game recolors the original sprites.

Regenerate from a checkout that contains the generated wiki artwork:

```bash
python3 extract_wiki_assets.py \
  --source /path/to/private-dungeon-blitz-r/src/client/content/localhost/wiki \
  --output wiki-assets
```
