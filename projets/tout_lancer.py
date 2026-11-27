"""Lance les trois analyses et met à jour les chiffres affichés par le portfolio."""
import importlib.util
import json
from pathlib import Path

ICI = Path(__file__).parent
PROJETS = {"rfm": "1-segmentation-rfm", "campagnes": "2-performance-campagnes", "tunnel": "3-tunnel-ab-test"}

resultats = {}
for cle, dossier in PROJETS.items():
    print(f"\n=== {dossier} ===")
    spec = importlib.util.spec_from_file_location(cle, ICI / dossier / "analyse.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    resultats[cle] = module.main()

sortie = ICI.parent / "assets" / "resultats.js"
sortie.parent.mkdir(exist_ok=True)
sortie.write_text("window.RESULTATS = " + json.dumps(resultats, ensure_ascii=False, default=float) + ";\n",
                  encoding="utf-8")
print(f"\nPortfolio mis à jour : {sortie}")
