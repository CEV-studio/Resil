"""
Générateur de lettre de résiliation de contrat d'électricité – PDF
Usage : python resiliation.py
"""

import sys
import os
import re
from datetime import datetime
import tkinter as tk
from tkinter import ttk, messagebox

try:
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.units import mm
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.lib.enums import TA_JUSTIFY, TA_LEFT
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
    from reportlab.lib import colors
except ImportError:
    tk.Tk().withdraw()
    messagebox.showerror(
        "Dépendance manquante",
        "reportlab n'est pas installé.\nLancez : pip install \"reportlab==3.6.13\"",
    )
    sys.exit(1)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def sanitize_filename(name: str) -> str:
    return re.sub(r'[^\w]', '_', name).strip('_')


# ---------------------------------------------------------------------------
# Génération du PDF
# ---------------------------------------------------------------------------

def generate_pdf(data: dict) -> str:
    date_fichier = datetime.today().strftime("%d%m%Y")
    nom_fichier = f"resiliation_{sanitize_filename(data['nom_societe'])}_{date_fichier}.pdf"
    filepath = os.path.join(os.getcwd(), nom_fichier)

    ML = MR = 25 * mm
    MT = 20 * mm
    MB = 20 * mm

    doc = SimpleDocTemplate(
        filepath,
        pagesize=A4,
        leftMargin=ML, rightMargin=MR,
        topMargin=MT, bottomMargin=MB,
    )

    normal = ParagraphStyle(
        "normal",
        fontName="Helvetica",
        fontSize=10,
        leading=15,
        textColor=colors.black,
        alignment=TA_LEFT,
    )
    justify = ParagraphStyle(
        "justify",
        parent=normal,
        alignment=TA_JUSTIFY,
        leading=16,
        spaceAfter=6,
    )
    objet = ParagraphStyle(
        "objet",
        parent=normal,
        fontName="Helvetica-Bold",
        fontSize=10,
        leading=15,
        spaceAfter=2,
    )

    s = []

    s.append(Paragraph(f"<b>{data['nom_societe']}</b>", normal))
    s.append(Paragraph(data['adresse_societe'], normal))
    s.append(Spacer(1, 6 * mm))

    s.append(Paragraph(data['adresse_fournisseur'], normal))
    s.append(Spacer(1, 8 * mm))

    s.append(Paragraph(f"Compte client : {data['nom_societe']}", normal))
    s.append(Paragraph(f"Réf. siret : {data['siret']}", normal))
    s.append(Paragraph(f"Date : {data['date_jour']}", normal))
    s.append(Spacer(1, 8 * mm))

    s.append(Paragraph("Objet : Résiliation du contrat de fourniture d'électricité", objet))
    s.append(Paragraph("Recommandé avec Accusé de Réception", objet))
    s.append(Spacer(1, 8 * mm))

    s.append(Paragraph(
        f"Je soussigné(e), <b>{data['nom_gerant']}</b>, en ma qualité de Gérant, dûment "
        f"habilité(e) à représenter la société <b>{data['nom_societe']}</b>, enregistrée "
        f"sous le numéro : <b>{data['siret']}</b>, vous demande par la présente de bien "
        f"vouloir mettre fin au contrat de fourniture d'électricité du PDL n° : "
        f"<b>{data['pdl']}</b>",
        justify,
    ))
    s.append(Spacer(1, 4 * mm))

    s.append(Paragraph(
        f"Suite à notre discussion téléphonique durant laquelle nous avons pu valider les "
        f"éléments de ce courrier, je souhaiterais que cette résiliation soit effective la "
        f"date d'anniversaire, à l'échéance prévue soit le <b>{data['echeance']}</b> à minuit.",
        justify,
    ))
    s.append(Spacer(1, 4 * mm))

    s.append(Paragraph(
        "Cette demande respecte le préavis de résiliation contractuel, comme vous nous l'avez "
        "confirmé. Ce courrier est dupliqué d'un envoi par mail.",
        justify,
    ))
    s.append(Spacer(1, 4 * mm))

    s.append(Paragraph(
        "Ainsi, conformément aux dispositions dudit contrat, ce dernier sera résilié de plein "
        "droit à la date indiquée ci-dessus.",
        justify,
    ))
    s.append(Spacer(1, 4 * mm))

    s.append(Paragraph(
        "A compter de cette date, le site sera rattaché au périmètre d'équilibre d'un autre "
        "fournisseur d'électricité.",
        justify,
    ))
    s.append(Spacer(1, 4 * mm))

    s.append(Paragraph(
        f"Je souhaiterais recevoir une facture de clôture de compte et une confirmation écrite "
        f"(par mail : <b>{data['email']}</b> ou par courrier postal <b>{data['nom_societe']}</b>, "
        f"<b>{data['adresse_postale']}</b>).",
        justify,
    ))
    s.append(Spacer(1, 6 * mm))

    s.append(Paragraph(
        "Vous souhaitant bonne réception de ce courrier, je vous prie d'agréer, Madame, "
        "Monsieur, l'expression de mes salutations distinguées.",
        justify,
    ))
    s.append(Spacer(1, 12 * mm))

    s.append(Paragraph("Date &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; Signature + tampon", normal))

    doc.build(s)
    return filepath


# ---------------------------------------------------------------------------
# Interface graphique
# ---------------------------------------------------------------------------

class ResiliationApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Résiliation contrat électricité")
        self.resizable(False, False)
        self._build_ui()
        self._center()

    def _center(self):
        self.update_idletasks()
        w, h = self.winfo_width(), self.winfo_height()
        sw, sh = self.winfo_screenwidth(), self.winfo_screenheight()
        self.geometry(f"+{(sw - w) // 2}+{(sh - h) // 2}")

    def _build_ui(self):
        PAD = {"padx": 10, "pady": 5}
        frame = ttk.Frame(self, padding=24)
        frame.grid(row=0, column=0, sticky="nsew")

        ttk.Label(
            frame,
            text="Résiliation — Contrat de fourniture d'électricité",
            font=("Helvetica", 13, "bold"),
        ).grid(row=0, column=0, columnspan=2, pady=(0, 18))

        fields = [
            ("Nom de la société *",                   "nom_societe"),
            ("Adresse de la société *",               "adresse_societe"),
            ("Adresse du fournisseur *",              "adresse_fournisseur"),
            ("Nom du gérant *",                       "nom_gerant"),
            ("Numéro SIRET *",                        "siret"),
            ("Numéro PDL *",                          "pdl"),
            ("Date d'échéance * (JJ/MM/AAAA)",        "echeance"),
            ("Email de confirmation *",               "email"),
            ("Adresse postale pour confirmation *",   "adresse_postale"),
        ]

        self.entries: dict[str, tk.StringVar] = {}

        for i, (label, key) in enumerate(fields, start=1):
            ttk.Label(frame, text=label).grid(row=i, column=0, sticky="w", **PAD)
            var = tk.StringVar()
            ttk.Entry(frame, textvariable=var, width=48).grid(
                row=i, column=1, sticky="ew", **PAD
            )
            self.entries[key] = var

        ttk.Button(
            frame, text="  Générer le PDF  ", command=self._generate
        ).grid(row=len(fields) + 1, column=0, columnspan=2, pady=(18, 4))

        ttk.Label(
            frame, text="* tous les champs sont obligatoires",
            foreground="grey", font=("Helvetica", 9),
        ).grid(row=len(fields) + 2, column=0, columnspan=2, pady=(0, 4))

    def _generate(self):
        data = {k: v.get().strip() for k, v in self.entries.items()}

        # Validation : champs vides
        empty = [k for k, v in data.items() if not v]
        if empty:
            messagebox.showerror("Champs manquants", "Veuillez remplir tous les champs.")
            return

        # Validation : format date
        if not re.fullmatch(r'\d{2}/\d{2}/\d{4}', data['echeance']):
            messagebox.showerror(
                "Format invalide",
                "La date d'échéance doit être au format JJ/MM/AAAA.\nExemple : 31/12/2025",
            )
            return

        data['date_jour'] = datetime.today().strftime("%d/%m/%Y")

        try:
            path = generate_pdf(data)
            messagebox.showinfo("PDF généré", f"Fichier créé :\n\n{path}")
        except Exception as exc:
            messagebox.showerror("Erreur", f"Impossible de générer le PDF :\n{exc}")


# ---------------------------------------------------------------------------

if __name__ == "__main__":
    ResiliationApp().mainloop()
