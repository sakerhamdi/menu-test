"""
Génère les QR codes du menu 3D (codes STATIQUES : ils n'expirent jamais).

Installation (une seule fois) :
    pip install "qrcode[pil]"

Utilisation :
    python generer_qr.py https://votre-nom.github.io/menu-the-wolf/

Résultat dans le dossier qr/ :
    qr/menu.png          -> à coller sur chaque table (ouvre tout le menu)
    qr/<id-du-plat>.png  -> à imprimer à côté du plat sur le menu papier (ouvre directement ce plat en 3D)
"""
import re
import sys
from pathlib import Path

import qrcode
from qrcode.constants import ERROR_CORRECT_H
from PIL import Image, ImageDraw, ImageFont

ICI = Path(__file__).resolve().parent
SORTIE = ICI / "qr"


def lire_plats():
    """Lit la liste PLATS directement dans index.html (pas besoin de la recopier)."""
    html = (ICI / "index.html").read_text(encoding="utf-8")
    plats = []
    for bloc in re.findall(r"\{\s*id:\s*\"[^\"]+\".*?\}", html, flags=re.S):
        pid = re.search(r"id:\s*\"([^\"]+)\"", bloc).group(1)
        nom = re.search(r"nom:\s*\"([^\"]+)\"", bloc)
        modele = re.search(r"modele:\s*\"([^\"]*)\"", bloc)
        if modele and modele.group(1):          # seulement les plats qui ont un modèle 3D
            plats.append((pid, nom.group(1) if nom else pid))
    return plats


def police(taille):
    try:
        return ImageFont.truetype("arial.ttf", taille)
    except OSError:
        try:
            return ImageFont.load_default(size=taille)
        except TypeError:
            return ImageFont.load_default()


def faire_qr(url, legende, fichier):
    qr = qrcode.QRCode(error_correction=ERROR_CORRECT_H, box_size=20, border=3)
    qr.add_data(url)
    qr.make(fit=True)
    img = qr.make_image(fill_color="black", back_color="white").convert("RGB")

    # Bande de texte sous le QR
    w, h = img.size
    bande = 110
    final = Image.new("RGB", (w, h + bande), "white")
    final.paste(img, (0, 0))
    d = ImageDraw.Draw(final)
    f = police(44)
    tw = d.textlength(legende, font=f)
    d.text(((w - tw) / 2, h + 20), legende, fill="black", font=f)
    final.save(fichier)
    print(f"  {fichier.name:<22} -> {url}")


def main():
    if len(sys.argv) < 2 or not sys.argv[1].startswith("http"):
        print("Utilisation : python generer_qr.py https://votre-site/  (l'adresse publique du menu)")
        sys.exit(1)

    base = sys.argv[1].rstrip("/") + "/"
    SORTIE.mkdir(exist_ok=True)
    print("QR codes créés :")
    faire_qr(base, "Scannez : menu en 3D", SORTIE / "menu.png")
    for pid, nom in lire_plats():
        faire_qr(f"{base}?plat={pid}", f"{nom} en 3D", SORTIE / f"{pid}.png")


if __name__ == "__main__":
    main()
