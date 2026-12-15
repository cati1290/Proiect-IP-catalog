
import tkinter as tk
from diplome import cere_elev_si_genereaza

# Catalog de test
catalog = {
    "Ion Popescu": {
        "nume": "Ion Popescu",
        "clasa": "IA1",
        "note": [9, 10, 8, 10],
        "observatii": []
    }
}

# Deschidem dialogul pentru alegerea elevului
root = tk.Tk()
root.withdraw()

cere_elev_si_genereaza(catalog)

root.destroy()
