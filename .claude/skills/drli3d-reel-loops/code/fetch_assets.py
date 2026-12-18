"""Download the CC-BY Sketchfab models for the PLA car-heat reel into ../assets/<uid>/model.glb.
Needs your Sketchfab API token (sketchfab.com > Settings > Password & API):
  Windows:  set SKETCHFAB_TOKEN=xxxx   then   python fetch_assets.py
  Mac/Linux: SKETCHFAB_TOKEN=xxxx python fetch_assets.py"""
import os, json, urllib.request
MODELS = {
    "9462b07c10244fd4a28d86846dc9e3a9": "Volvo S90 Recharge by lazercar (the hero car + dashboard)",
    "4328dea00e47497dbeac73c556121bc9": "iPhone 13 Pro Max by DatSketch (phone in the mount)",
    "0e60e12f253442ee8baffa3d9afb2c3d": "Dubai, UAE by jack.simmons (skyline in the distance)",
    "407fb64c44be4e1888db246b447f811b": "Bambu Lab A1 Mini by neilvfx (workshop printer)",
    "ebe7c5e98a7448b5abb2eaf0cb22b766": "Low Poly Small car by scailman (parked car)",
    "aeb2699532b4402e8b75ec8888b800b9": "Low-Poly Sedan by scailman (parked car)",
}
TOKEN = os.environ.get("SKETCHFAB_TOKEN", "")
DEST = os.environ.get("ASSETS", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets"))
for uid, name in MODELS.items():
    out = os.path.join(DEST, uid, "model.glb")
    if os.path.exists(out) and os.path.getsize(out) > 0: print("have", name); continue
    os.makedirs(os.path.dirname(out), exist_ok=True)
    req = urllib.request.Request(f"https://api.sketchfab.com/v3/models/{uid}/download", headers={"Authorization": f"Token {TOKEN}"} if TOKEN else {})
    url = json.load(urllib.request.urlopen(req))["glb"]["url"]
    urllib.request.urlretrieve(url, out); print("got ", name)
print("assets in", os.path.abspath(DEST))
