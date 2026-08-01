"""
Ajoute GuiDocument.xml dans ratelier.FCStd pour l'affichage dans FreeCAD GUI.
À relancer après chaque génération de modele.py.
"""
import zipfile, os, shutil

FCSTD   = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ratelier.FCStd")
FCSTD_BAK = FCSTD + ".bak"
FCSTD_TMP = FCSTD + ".tmp"

COULEURS = {
    "Montant_G":       "3395469055",
    "Montant_D":       "3395469055",
    "Bras_G_bas":      "4042280703",
    "Bras_G_milieu":   "3726028543",
    "Bras_G_haut":     "4042280703",
    "Bras_D_bas":      "4042280703",
    "Bras_D_milieu":   "3726028543",
    "Bras_D_haut":     "4042280703",
}

def vp_xml(nom, couleur):
    return f"""        <ViewProvider name="{nom}" expanded="0">
            <Properties Count="2">
                <Property name="ShapeColor" type="App::PropertyColor">
                    <PropertyColor value="{couleur}"/>
                </Property>
                <Property name="Visibility" type="App::PropertyBool">
                    <Bool value="true"/>
                </Property>
            </Properties>
        </ViewProvider>"""

entries = "\n".join(vp_xml(n, c) for n, c in COULEURS.items())
GUI_XML = f"""<?xml version='1.0' encoding='utf-8'?>
<Document SchemaVersion="1">
    <ViewProviderData Count="{len(COULEURS)}">
{entries}
    </ViewProviderData>
    <Camera settings="OrthographicCamera {{  viewportMapping ADJUST_CAMERA  position 518 -2200 900  orientation 0.9773 0.1385 0.1581 0.0224  nearDistance 100  farDistance 5000  aspectRatio 1  focalDistance 2200  height 2000  }}"/>
    <ActiveView name="View"/>
</Document>
"""

shutil.copy2(FCSTD, FCSTD_BAK)
with zipfile.ZipFile(FCSTD, "r") as zin, zipfile.ZipFile(FCSTD_TMP, "w", zipfile.ZIP_DEFLATED) as zout:
    for item in zin.infolist():
        if item.filename != "GuiDocument.xml":
            zout.writestr(item, zin.read(item.filename))
    zout.writestr("GuiDocument.xml", GUI_XML.encode("utf-8"))
os.replace(FCSTD_TMP, FCSTD)
print(f"✓ {FCSTD} mis à jour")
print("Rechargez dans FreeCAD puis relancez la macro afficher_ratelier.")
