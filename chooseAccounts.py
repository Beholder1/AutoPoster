import tkinter as tk
from tkinter import ttk


class ChooseAccounts:
    """Okno wyboru kont; po kliknięciu „Uruchom" zamyka się i wywołuje on_chosen(lista_nazw_kont)."""

    def __init__(self, db, number_of_accounts, on_chosen):
        active_color = "#FDA50F"
        menu_color = '#FD6A02'

        root = tk.Toplevel()
        frame = tk.Frame(root, background='#FCFCFF')
        frame.grid(row=0, column=0)

        names = sorted(i[0] for i in db.fetch("parts", "name"))
        combos = []
        for i in range(1, number_of_accounts + 1):
            ttk.Label(frame, text="Konto " + str(i) + ": ", background="#FCFCFF", foreground="black",
                      font=('Verdana', 12)).grid(row=i, column=0)
            combo = ttk.Combobox(frame, state="readonly", values=names)
            combo.grid(row=i, column=1)
            combos.append(combo)

        def run():
            accounts = [combo.get() for combo in combos]
            root.destroy()
            on_chosen(accounts)

        button = tk.Button(frame, text="Uruchom", background=menu_color, activebackground=active_color, relief=tk.SOLID,
                           borderwidth=1, command=run)
        button.grid(row=number_of_accounts + 1, column=1)
