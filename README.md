# Minecraft World Recovery Software

My world broke. This is the duct tape.

`rebuild.py` digs the latest live chunks out of a copied Quenq browser IndexedDB and turns them into Minecraft region files.

1. Install Python dependencies: `pip install -r requirements.txt`.
2. Put copies of `https_quenq.com_0.indexeddb.leveldb` and `https_quenq.com_0.indexeddb.blob` beside the script.
3. Run `python rebuild.py`.

Hardcoded for `worlds/pico1/`. Edit that path for your world. It writes **and overwrites** `pico1-IMPORT.zip`. Work on backups. Recovery is best effort.

No browser databases or saved worlds are uploaded here. Dependencies install separately; the old local `deps` folder is optional. MIT for this script.
