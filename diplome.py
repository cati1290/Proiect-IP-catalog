
import os
import re
import tkinter as tk
from tkinter import messagebox, simpledialog
from datetime import date

from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib import colors
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont


def genereaza_diploma(catalog, nume_elev):

    # Cautam elevul dupa numele salvat in catalog
    elev = None

    for id_elev, date_elev in catalog.items():
        if date_elev["nume"].lower() == nume_elev.lower():
            elev = date_elev
            break

    if elev is None:
        messagebox.showerror(
            "Eroare",
            "Elevul nu exista in catalog."
        )
        return

    nume = elev["nume"]
    note = elev["note"]

    # Verificam daca elevul are note
    if len(note) == 0:
        messagebox.showerror(
            "Eroare",
            "Elevul nu are note pentru calcularea mediei."
        )
        return

    # Calculam media elevului
    media = sum(note) / len(note)

    # Cream folderul pentru diplome
    os.makedirs("diplome", exist_ok=True)

    # Pregatim numele fisierului
    nume_fisier = re.sub(r'[\\/:*?"<>|]', "_", nume)

    cale = os.path.join(
        "diplome",
        "Diploma_" + nume_fisier + ".pdf"
    )

    # Cream diploma PDF
    pdf = canvas.Canvas(
        cale,
        pagesize=landscape(A4)
    )

    latime, inaltime = landscape(A4)

    # Stabilim fonturile
    font_normal = "Helvetica"
    font_bold = "Helvetica-Bold"

    if os.path.exists(r"C:\Windows\Fonts\arial.ttf"):
        pdfmetrics.registerFont(
            TTFont("ArialRoman", r"C:\Windows\Fonts\arial.ttf")
        )
        font_normal = "ArialRoman"

    if os.path.exists(r"C:\Windows\Fonts\arialbd.ttf"):
        pdfmetrics.registerFont(
            TTFont("ArialBold", r"C:\Windows\Fonts\arialbd.ttf")
        )
        font_bold = "ArialBold"

    # Desenam fundalul
    pdf.setFillColor(colors.white)
    pdf.rect(0, 0, latime, inaltime, fill=1)

    # Desenam chenarul
    pdf.setStrokeColor(colors.darkgoldenrod)
    pdf.setLineWidth(5)
    pdf.rect(25, 25, latime - 50, inaltime - 50)

    # Desenam al doilea chenar
    pdf.setLineWidth(1)
    pdf.rect(35, 35, latime - 70, inaltime - 70)

    # Titlul diplomei
    pdf.setFillColor(colors.darkblue)
    pdf.setFont(font_bold, 30)
    pdf.drawCentredString(
        latime / 2,
        inaltime - 120,
        "DIPLOMA DE ABSOLVIRE"
    )

    # Text introductiv
    pdf.setFillColor(colors.black)
    pdf.setFont(font_normal, 18)
    pdf.drawCentredString(
        latime / 2,
        inaltime - 190,
        "Se acorda elevului/studentului"
    )

    # Numele elevului
    pdf.setFillColor(colors.darkred)
    pdf.setFont(font_bold, 27)
    pdf.drawCentredString(
        latime / 2,
        inaltime - 245,
        nume
    )

    # Clasa elevului
    pdf.setFillColor(colors.black)
    pdf.setFont(font_normal, 16)
    pdf.drawCentredString(
        latime / 2,
        inaltime - 290,
        "Clasa: " + elev["clasa"]
    )

    # Media elevului
    pdf.setFont(font_bold, 20)
    pdf.setFillColor(colors.darkblue)
    pdf.drawCentredString(
        latime / 2,
        inaltime - 340,
        f"Media obtinuta: {media:.2f}"
    )

    # Data generarii
    pdf.setFillColor(colors.black)
    pdf.setFont(font_normal, 12)
    pdf.drawString(
        75,
        75,
        "Data: " + date.today().strftime("%d.%m.%Y")
    )

    # Semnatura
    pdf.drawRightString(
        latime - 75,
        75,
        "Semnatura profesorului"
    )

    # Salvam PDF-ul
    pdf.save()

    messagebox.showinfo(
        "Succes",
        f"Diploma pentru {nume} a fost generata!\n\n"
        f"Media: {media:.2f}\n"
        f"Fisier: {cale}"
    )


def cere_elev_si_genereaza(catalog):

    # Cerem numele elevului
    nume = simpledialog.askstring(
        "Generare diploma",
        "Introduceti numele elevului:"
    )

    if nume is None:
        return

    nume = nume.strip()

    if nume == "":
        messagebox.showwarning(
            "Atentie",
            "Nu ati introdus numele elevului."
        )
        return

    # Generam diploma
    genereaza_diploma(catalog, nume)
