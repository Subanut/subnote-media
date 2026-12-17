# subnote-media

Verejné obrázky pre Instagram @subnote_official. Instagram si ich odtiaľto sťahuje pri uverejnení.

## tools/render.py

Vyrenderuje carousel v štýle SUBNOTE (1080×1350 JPG) zo súboru so slidmi. Používa ho Social Flow pri príprave
nových príspevkov. Popis vstupu je na začiatku skriptu.

```
pip install playwright && python3 -m playwright install chromium
python3 tools/render.py spec.json ig/2027-02-03-off-record-09
```
