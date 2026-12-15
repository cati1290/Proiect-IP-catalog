import sys
sys.dont_write_bytecode = True

import json
import os
import tkinter as tk
from tkinter import messagebox

from elevi.elevi import adauga_elev, sterge_elev
from note.note import adauga_nota, sterge_nota
from observatii.observatii import adauga_observatie
from statistici.statistici import (
    calculeaza_medie_elev,
    arata_diagrama_clase,
    arata_evolutie_elev,
)
from export.export import arata_fereastra_export, salveaza_cu_dialog
from diplome import cere_elev_si_genereaza

FISIER_DATE = "catalog_date.json"
catalog = {}
lista_id_afisate = []


def salveaza_date():
    with open(FISIER_DATE, mode="w", encoding="utf-8") as f:
        json.dump(catalog, f, indent=4, ensure_ascii=False)


def incarca_date():
    if os.path.exists(FISIER_DATE):
        with open(FISIER_DATE, mode="r", encoding="utf-8") as f:
            date = json.load(f)
            catalog.clear()
            for k in date:
                catalog[k] = date[k]
    else:
        date_initiale = [
            ("Ion Popescu", "IA1", [5, 7, 9, 8], "Progres constant pe tot semestrul"),
            ("Maria Ionescu", "IA1", [9, 10, 9, 10], "Participare activa la seminar"),
            ("Andrei Radu", "IA2", [10, 9, 8], "Rezultate foarte bune la proiect"),
            ("Elena Dumitrescu", "IA1", [7, 8, 7], "Teme predate la timp"),
            ("Mihai Georgescu", "IA2", [6, 5, 7, 6], "Necesita mai multa practica la Python"),
            ("Ioana Stan", "IA2", [8, 9, 8], "Colaborare buna in echipa"),
            ("Alexandru Marin", "IA3", [4, 5, 4], "Absente la laborator, necesita recuperare"),
            ("Sofia Vasilescu", "IA3", [9, 8, 10, 9], "Lucrare de laborator exemplara"),
            ("Cristian Stoica", "IA3", [6, 7, 5], "Evolutie oscilanta pe parcursul semestrului"),
            ("Bianca Matei", "IA1", [8, 8, 9], "Foarte atenta la detalii"),
        ]

        for nume, clasa, note_elev, obs in date_initiale:
            adauga_elev(catalog, nume, nume, clasa)
            for nota in note_elev:
                adauga_nota(catalog, nume, nota)
            if obs != "":
                adauga_observatie(catalog, nume, obs)

        salveaza_date()


def obtine_elev_selectat():
    selectie = listbox_elevi.curselection()
    if len(selectie) == 0:
        return None
    index = selectie[0]
    if 0 <= index < len(lista_id_afisate):
        return lista_id_afisate[index]
    return None


def actualizeaza_lista_elevi(id_de_selectat=None):
    termen = entry_cautare.get().strip().lower()
    listbox_elevi.delete(0, tk.END)
    lista_id_afisate.clear()

    index_selectie = None
    for id_elev in catalog:
        elev = catalog[id_elev]
        text_cautare = (elev["nume"] + " " + elev["clasa"]).lower()
        if termen == "" or termen in text_cautare:
            medie = calculeaza_medie_elev(elev)
            linie = f"{elev['nume']} ({elev['clasa']}) - Media: {medie}"
            listbox_elevi.insert(tk.END, linie)
            lista_id_afisate.append(id_elev)
            if id_de_selectat == id_elev:
                index_selectie = len(lista_id_afisate) - 1

    if index_selectie is not None:
        listbox_elevi.selection_set(index_selectie)
        listbox_elevi.activate(index_selectie)

    actualizeaza_detalii_elev()


def actualizeaza_detalii_elev(event=None):
    id_elev = obtine_elev_selectat()
    listbox_note.delete(0, tk.END)
    listbox_observatii.delete(0, tk.END)

    if id_elev is None or id_elev not in catalog:
        label_info_elev.config(text="Selecteaza un elev din lista din stanga")
        return

    elev = catalog[id_elev]
    medie = calculeaza_medie_elev(elev)
    label_info_elev.config(
        text=f"Elev: {elev['nume']}   |   Clasa: {elev['clasa']}   |   Media: {medie}"
    )

    for i in range(len(elev["note"])):
        listbox_note.insert(tk.END, f"{i + 1}. Nota: {elev['note'][i]}")

    for i in range(len(elev["observatii"])):
        listbox_observatii.insert(tk.END, f"- {elev['observatii'][i]}")


def actiune_adauga_elev():
    nume = entry_nume.get().strip()
    clasa = entry_clasa.get().strip()

    if nume == "" or clasa == "":
        messagebox.showwarning("Date incomplete", "Introdu numele si clasa elevului.")
        return

    if adauga_elev(catalog, nume, nume, clasa):
        entry_nume.delete(0, tk.END)
        entry_clasa.delete(0, tk.END)
        salveaza_date()
        actualizeaza_lista_elevi(id_de_selectat=nume)
    else:
        messagebox.showwarning("Elev existent", f"Elevul '{nume}' exista deja in catalog.")


def actiune_sterge_elev():
    id_elev = obtine_elev_selectat()
    if id_elev is None:
        messagebox.showwarning("Selectie lipsa", "Selecteaza mai intai un elev din lista.")
        return

    confirmat = messagebox.askyesno(
        "Confirmare stergere",
        f"Sigur vrei sa stergi elevul '{catalog[id_elev]['nume']}' din catalog?"
    )
    if confirmat:
        sterge_elev(catalog, id_elev)
        salveaza_date()
        actualizeaza_lista_elevi()


def actiune_adauga_nota():
    id_elev = obtine_elev_selectat()
    if id_elev is None:
        messagebox.showwarning("Selectie lipsa", "Selecteaza mai intai un elev din lista.")
        return

    text_nota = entry_nota.get().strip()
    try:
        valoare = float(text_nota)
        if valoare.is_integer():
            valoare = int(valoare)
    except ValueError:
        messagebox.showwarning("Nota invalida", "Introdu o valoare numerica intre 1 si 10.")
        return

    if not (1 <= valoare <= 10):
        messagebox.showwarning("Nota invalida", "Nota trebuie sa fie intre 1 si 10.")
        return

    adauga_nota(catalog, id_elev, valoare)
    entry_nota.delete(0, tk.END)
    salveaza_date()
    actualizeaza_lista_elevi(id_de_selectat=id_elev)


def actiune_sterge_nota():
    id_elev = obtine_elev_selectat()
    if id_elev is None:
        messagebox.showwarning("Selectie lipsa", "Selecteaza mai intai un elev din lista.")
        return

    selectie_nota = listbox_note.curselection()
    if len(selectie_nota) == 0:
        messagebox.showwarning("Selectie lipsa", "Selecteaza nota pe care vrei sa o stergi.")
        return

    numar_nota = selectie_nota[0] + 1
    sterge_nota(catalog, id_elev, numar_nota)
    salveaza_date()
    actualizeaza_lista_elevi(id_de_selectat=id_elev)


def actiune_adauga_observatie():
    id_elev = obtine_elev_selectat()
    if id_elev is None:
        messagebox.showwarning("Selectie lipsa", "Selecteaza mai intai un elev din lista.")
        return

    text_obs = entry_observatie.get().strip()
    if text_obs == "":
        messagebox.showwarning("Observatie goala", "Scrie o observatie inainte de adaugare.")
        return

    adauga_observatie(catalog, id_elev, text_obs)
    entry_observatie.delete(0, tk.END)
    salveaza_date()
    actualizeaza_detalii_elev()


def actiune_evolutie_selectat():
    id_elev = obtine_elev_selectat()
    if id_elev is None:
        messagebox.showwarning("Selectie lipsa", "Selecteaza un elev pentru a-i vedea evolutia.")
        return
    arata_evolutie_elev(catalog, id_elev)


incarca_date()

root = tk.Tk()
root.title("Catalog Studenți / Elevi")
root.geometry("920x580")
root.configure(bg="#F8FAFC")

bara_meniu = tk.Menu(root)
meniu_fisier = tk.Menu(bara_meniu, tearoff=0)
meniu_fisier.add_command(label="Salveaza datele", command=salveaza_date)
meniu_fisier.add_separator()
meniu_fisier.add_command(label="Export CSV...", command=lambda: salveaza_cu_dialog(catalog, "csv"))
meniu_fisier.add_command(label="Export Excel...", command=lambda: salveaza_cu_dialog(catalog, "excel"))
meniu_fisier.add_command(label="Export PDF...", command=lambda: salveaza_cu_dialog(catalog, "pdf"))
meniu_fisier.add_separator()
meniu_fisier.add_command(label="Iesire", command=root.destroy)
bara_meniu.add_cascade(label="Fisier", menu=meniu_fisier)

meniu_statistici = tk.Menu(bara_meniu, tearoff=0)
meniu_statistici.add_command(label="Diagrama pe clase", command=lambda: arata_diagrama_clase(catalog))
meniu_statistici.add_command(label="Evolutia elevului selectat", command=actiune_evolutie_selectat)
bara_meniu.add_cascade(label="Statistici", menu=meniu_statistici)
root.config(menu=bara_meniu)

header = tk.Frame(root, bg="#1E293B", height=60)
header.pack(fill="x")
header.pack_propagate(False)
tk.Label(
    header, text="Catalog Studenți / Elevi",
    bg="#1E293B", fg="white", font=("Helvetica", 16, "bold")
).pack(anchor="w", padx=20, pady=(8, 0))
tk.Label(
    header, text="Gestiune elevi, note, observatii, statistici si export",
    bg="#1E293B", fg="#94A3B8", font=("Helvetica", 10)
).pack(anchor="w", padx=20)

continut = tk.Frame(root, bg="#F8FAFC")
continut.pack(fill="both", expand=True, padx=15, pady=10)

cadru_stanga = tk.LabelFrame(
    continut, text=" Elevi inregistrati ", bg="#F8FAFC", fg="#0F172A",
    font=("Helvetica", 11, "bold"), padx=10, pady=10
)
cadru_stanga.pack(side="left", fill="both", expand=True, padx=(0, 8))

frame_cautare = tk.Frame(cadru_stanga, bg="#F8FAFC")
frame_cautare.pack(fill="x", pady=(0, 6))
tk.Label(frame_cautare, text="Cauta:", bg="#F8FAFC", font=("Helvetica", 10)).pack(side="left")
entry_cautare = tk.Entry(frame_cautare, font=("Helvetica", 10))
entry_cautare.pack(side="left", fill="x", expand=True, padx=(6, 0))
entry_cautare.bind("<KeyRelease>", lambda e: actualizeaza_lista_elevi())

frame_lista_elevi = tk.Frame(cadru_stanga, bg="#F8FAFC")
frame_lista_elevi.pack(fill="both", expand=True)

scroll_elevi = tk.Scrollbar(frame_lista_elevi)
scroll_elevi.pack(side="right", fill="y")

listbox_elevi = tk.Listbox(
    frame_lista_elevi, font=("Helvetica", 10),
    yscrollcommand=scroll_elevi.set, exportselection=False
)
listbox_elevi.pack(side="left", fill="both", expand=True)
scroll_elevi.config(command=listbox_elevi.yview)
listbox_elevi.bind("<<ListboxSelect>>", actualizeaza_detalii_elev)

frame_form_elev = tk.Frame(cadru_stanga, bg="#F8FAFC")
frame_form_elev.pack(fill="x", pady=(10, 0))

tk.Label(frame_form_elev, text="Nume:", bg="#F8FAFC", font=("Helvetica", 10)).grid(row=0, column=0, sticky="w")
entry_nume = tk.Entry(frame_form_elev, font=("Helvetica", 10))
entry_nume.grid(row=0, column=1, sticky="ew", padx=5, pady=2)

tk.Label(frame_form_elev, text="Clasa:", bg="#F8FAFC", font=("Helvetica", 10)).grid(row=1, column=0, sticky="w")
entry_clasa = tk.Entry(frame_form_elev, font=("Helvetica", 10))
entry_clasa.grid(row=1, column=1, sticky="ew", padx=5, pady=2)
frame_form_elev.columnconfigure(1, weight=1)

frame_butoane_elev = tk.Frame(cadru_stanga, bg="#F8FAFC")
frame_butoane_elev.pack(fill="x", pady=(8, 0))
tk.Button(frame_butoane_elev, text="Adauga elev", command=actiune_adauga_elev).pack(side="left", expand=True, fill="x", padx=(0, 4))
tk.Button(frame_butoane_elev, text="Sterge elevul selectat", command=actiune_sterge_elev).pack(side="left", expand=True, fill="x", padx=(4, 0))

cadru_dreapta = tk.Frame(continut, bg="#F8FAFC")
cadru_dreapta.pack(side="right", fill="both", expand=True, padx=(8, 0))

label_info_elev = tk.Label(
    cadru_dreapta, text="Selecteaza un elev din lista din stanga",
    bg="#E2E8F0", fg="#0F172A", font=("Helvetica", 10, "bold"), pady=8
)
label_info_elev.pack(fill="x", pady=(0, 8))

cadru_note = tk.LabelFrame(
    cadru_dreapta, text=" Note elev ", bg="#F8FAFC", fg="#0F172A",
    font=("Helvetica", 11, "bold"), padx=10, pady=8
)
cadru_note.pack(fill="both", expand=True, pady=(0, 8))

listbox_note = tk.Listbox(cadru_note, height=5, font=("Helvetica", 10), exportselection=False)
listbox_note.pack(fill="both", expand=True)

frame_actiuni_note = tk.Frame(cadru_note, bg="#F8FAFC")
frame_actiuni_note.pack(fill="x", pady=(8, 0))
tk.Label(frame_actiuni_note, text="Nota (1-10):", bg="#F8FAFC", font=("Helvetica", 10)).pack(side="left")
entry_nota = tk.Entry(frame_actiuni_note, width=8, font=("Helvetica", 10))
entry_nota.pack(side="left", padx=6)
tk.Button(frame_actiuni_note, text="Adauga nota", command=actiune_adauga_nota).pack(side="left", padx=(0, 6))
tk.Button(frame_actiuni_note, text="Sterge nota selectata", command=actiune_sterge_nota).pack(side="right")

cadru_obs = tk.LabelFrame(
    cadru_dreapta, text=" Observatii elev ", bg="#F8FAFC", fg="#0F172A",
    font=("Helvetica", 11, "bold"), padx=10, pady=8
)
cadru_obs.pack(fill="both", expand=True)

listbox_observatii = tk.Listbox(cadru_obs, height=5, font=("Helvetica", 10), exportselection=False)
listbox_observatii.pack(fill="both", expand=True)

frame_actiuni_obs = tk.Frame(cadru_obs, bg="#F8FAFC")
frame_actiuni_obs.pack(fill="x", pady=(8, 0))
entry_observatie = tk.Entry(frame_actiuni_obs, font=("Helvetica", 10))
entry_observatie.pack(side="left", fill="x", expand=True, padx=(0, 6))
tk.Button(frame_actiuni_obs, text="Adauga observatie", command=actiune_adauga_observatie).pack(side="right")

bara_jos = tk.Frame(root, bg="#E2E8F0", pady=10)
bara_jos.pack(fill="x", side="bottom")

tk.Button(
    bara_jos, text="Diagrama pe clase", width=22,
    command=lambda: arata_diagrama_clase(catalog)
).pack(side="left", padx=(20, 8))

tk.Button(
    bara_jos, text="Evolutie elev selectat", width=22,
    command=actiune_evolutie_selectat
).pack(side="left", padx=8)

tk.Button(
    bara_jos, text="Export catalog (CSV / Excel / PDF)", width=28,
    command=lambda: arata_fereastra_export(catalog)
).pack(side="right", padx=(8, 20))

tk.Button(
    root,
    text="Generare diploma de absolvire",
    command=lambda: cere_elev_si_genereaza(catalog)
).pack(pady=10)

if len(catalog) > 0:
    primul_id = next(iter(catalog))
    actualizeaza_lista_elevi(id_de_selectat=primul_id)

root.mainloop()

