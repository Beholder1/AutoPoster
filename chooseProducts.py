import re
import tkinter as tk
from tkinter import messagebox, ttk

from script import mainScript


class ChooseProducts:
    def __init__(self, db, number_of_products, hide: bool, only_one: bool, accounts):
        self.db = db
        active_color = "#FDA50F"
        menu_color = '#FD6A02'

        def open_script(hide, accounts, products, images):
            root.destroy()
            mainScript.MainScript(self.db, hide, accounts, products, images)

        def on_select(event):
            number_of_images['text'] = "Liczba zdjęć: " + str(self.db.count_all_images_by_product(combo1.get()))

        root = tk.Toplevel()

        frame = tk.Frame(root, background='#FCFCFF')
        frame.grid(row=0, column=0)

        l = sorted(i[0] for i in self.db.fetch("product", "productName"))
        i = 1
        combos = []
        entries = []
        if only_one:
            ttk.Label(frame, text="Produkt: ", background="#FCFCFF", foreground="black", font=('Verdana', 12)).grid(
                row=0, column=0)
            number_of_images = ttk.Label(frame, background="#FCFCFF", foreground="black", font=('Verdana', 12))
            number_of_images.grid(row=0, column=2)
            combo1 = ttk.Combobox(frame, state="readonly", values=l)
            combo1.grid(row=0, column=1)
            combo1.bind('<<ComboboxSelected>>', on_select)

            while i <= number_of_products:
                count = "Produkt " + str(i) + ": "
                ttk.Label(frame, text=count, background="#FCFCFF", foreground="black", font=('Verdana', 12)).grid(row=i,
                                                                                                                  column=0)
                image = ttk.Entry(frame)
                image.grid(row=i, column=2)
                entries.append(image)
                i += 1
        else:
            while i <= number_of_products:
                count = "Produkt " + str(i) + ": "
                ttk.Label(frame, text=count).grid(row=i, column=0)
                combo = ttk.Combobox(frame, state="readonly", values=l)
                combo.grid(row=i, column=1)
                combos.append(combo)
                image = tk.Entry(frame)
                image.grid(row=i, column=3)
                entries.append(image)
                i += 1

        def products_get():
            if only_one:
                return [combo1.get()] * number_of_products
            return [combo.get() for combo in combos]

        def images_get(products):
            # Numery zdjęć rozdzielone przecinkami (tolerujemy też spacje i średniki).
            # Zwraca None i pokazuje komunikat, gdy któryś wpis jest błędny.
            images = []
            for index, entry in enumerate(entries):
                label = "Produkt " + str(index + 1)
                if not products[index]:
                    messagebox.showerror("Błąd", label + ": nie wybrano produktu.", parent=root)
                    return None
                parts = [p for p in re.split(r"[,;\s]+", entry.get().strip()) if p]
                if not parts:
                    messagebox.showerror("Błąd", label + ": podaj numery zdjęć, np. 1,2,3.", parent=root)
                    return None
                available = self.db.count_all_images_by_product(products[index])
                for part in parts:
                    if not part.isdigit() or not 1 <= int(part) <= available:
                        messagebox.showerror(
                            "Błąd",
                            label + ": niepoprawny numer zdjęcia '" + part + "'.\n"
                            "Podaj numery od 1 do " + str(available) + " rozdzielone przecinkami, np. 1,2,3.",
                            parent=root)
                        return None
                images.append(parts)
            return images

        def run():
            products = products_get()
            images = images_get(products)
            if images is None:
                return
            open_script(hide, accounts, products, images)

        button = tk.Button(frame, text="Uruchom", background=menu_color, activebackground=active_color, relief=tk.SOLID,
                           borderwidth=1, command=run)
        button.grid(row=number_of_products + 1, column=1)
