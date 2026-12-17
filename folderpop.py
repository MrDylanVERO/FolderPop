"""Cartelle Colorate - crea cartelle (o colora quelle esistenti) con un'icona del colore che vuoi.

Funziona con il metodo ufficiale di Windows: dentro la cartella mette un'icona nascosta (.colore.ico)
e un file desktop.ini nascosto che dice a Esplora File di usarla. L'icona viaggia con la cartella.
"""
import ctypes
import os
import sys
import shutil
import subprocess
import tkinter as tk
from tkinter import colorchooser, filedialog, messagebox

from PIL import Image, ImageDraw

COLORI = [
    ('Rosso', '#E53935'), ('Arancione', '#FB8C00'), ('Giallo', '#FDD835'), ('Verde', '#43A047'),
    ('Azzurro', '#29B6F6'), ('Blu', '#1E5BD8'), ('Viola', '#8E24AA'), ('Rosa', '#EC407A'),
    ('Marrone', '#795548'), ('Grigio', '#757575'), ('Nero', '#263238'), ('Bianco', '#ECEFF1'),
]
ICO_NOME = '.colore.ico'


def scurisci(hex_, f):
    r, g, b = (int(hex_[i:i + 2], 16) for i in (1, 3, 5))
    return tuple(max(0, min(255, int(c * f))) for c in (r, g, b))


def disegna_cartella(colore, lato=256):
    """Disegna un'icona a forma di cartella nel colore scelto."""
    s = lato * 4  # disegno in grande e poi riduco: bordi lisci
    im = Image.new('RGBA', (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    u = s / 32
    retro, fronte, luce = scurisci(colore, .78), scurisci(colore, 1.0), scurisci(colore, 1.18)
    # ombra
    d.rounded_rectangle((2 * u, 8.6 * u, 30.4 * u, 27.6 * u), radius=2 * u, fill=(0, 0, 0, 60))
    # linguetta + retro
    d.rounded_rectangle((2 * u, 5 * u, 13 * u, 10 * u), radius=1.5 * u, fill=retro)
    d.rounded_rectangle((2 * u, 7 * u, 30 * u, 26 * u), radius=2 * u, fill=retro)
    # foglio bianco che spunta
    d.rounded_rectangle((4 * u, 9 * u, 28 * u, 20 * u), radius=1 * u, fill=(250, 250, 250))
    # fronte
    d.rounded_rectangle((2 * u, 11 * u, 30 * u, 26 * u), radius=2 * u, fill=fronte)
    d.rectangle((2.6 * u, 11.4 * u, 29.4 * u, 12.4 * u), fill=luce)
    return im.resize((lato, lato), Image.LANCZOS)


def aggiorna_esplora_file(cartella):
    try:
        sh = ctypes.windll.shell32
        sh.SHChangeNotify(0x00001000, 0x0005, ctypes.c_wchar_p(cartella), None)  # SHCNE_UPDATEDIR
        sh.SHChangeNotify(0x08000000, 0x0000, None, None)                          # SHCNE_ASSOCCHANGED
    except Exception:
        pass


def colora(cartella, colore):
    cartella = os.path.abspath(cartella)
    os.makedirs(cartella, exist_ok=True)
    ico = os.path.join(cartella, ICO_NOME)
    ini = os.path.join(cartella, 'desktop.ini')
    backup = os.path.join(cartella, '.folderpop-original-desktop.ini')
    if os.path.exists(ini) and not os.path.exists(backup) and not os.path.exists(ico):
        shutil.copy2(ini, backup)
        subprocess.run(['attrib', '+h', backup], capture_output=True)
    for f in (ico, ini):  # togli gli attributi nascosto/sistema per poter sovrascrivere
        if os.path.exists(f):
            subprocess.run(['attrib', '-h', '-s', '-r', f], capture_output=True)
    disegna_cartella(colore).save(ico, sizes=[(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)])
    with open(ini, 'w', encoding='utf-16', newline='') as f:
        f.write(f'[.ShellClassInfo]\r\nIconResource={ICO_NOME},0\r\n[ViewState]\r\nMode=\r\nVid=\r\nFolderType=Generic\r\n')
    subprocess.run(['attrib', '+h', '+s', ico], capture_output=True)
    subprocess.run(['attrib', '+h', '+s', ini], capture_output=True)
    subprocess.run(['attrib', '+r', cartella], capture_output=True)  # serve a Windows per leggere desktop.ini
    aggiorna_esplora_file(cartella)


def togli_colore(cartella):
    if not os.path.isfile(os.path.join(cartella, ICO_NOME)):
        return
    for nome in (ICO_NOME, 'desktop.ini'):
        f = os.path.join(cartella, nome)
        if os.path.exists(f):
            subprocess.run(['attrib', '-h', '-s', '-r', f], capture_output=True)
            os.remove(f)
    backup = os.path.join(cartella, '.folderpop-original-desktop.ini')
    if os.path.isfile(backup):
        restored = os.path.join(cartella, 'desktop.ini')
        shutil.copy2(backup, restored)
        subprocess.run(['attrib', '+h', '+s', restored], capture_output=True)
    else:
        subprocess.run(['attrib', '-r', cartella], capture_output=True)
    aggiorna_esplora_file(cartella)


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title('FolderPop · MrDylan')
        self.iconbitmap(os.path.join(getattr(sys, '_MEIPASS', os.path.dirname(__file__)), 'assets', 'FolderPop.ico'))
        self.resizable(False, False)
        self.configure(bg='#1E1E24', padx=18, pady=16)
        self.colore = tk.StringVar(value=COLORI[0][1])
        self.posizione = tk.StringVar(value=os.path.join(os.path.expanduser('~'), 'Desktop'))
        self.nome = tk.StringVar(value='Nuova cartella')
        F = ('Segoe UI', 10); B = ('Segoe UI Semibold', 10)
        lab = dict(bg='#1E1E24', fg='white', font=B)

        tk.Label(self, text='Nome cartella', **lab).grid(row=0, column=0, sticky='w')
        tk.Entry(self, textvariable=self.nome, font=F, width=40).grid(row=1, column=0, columnspan=2, sticky='we', pady=(2, 10))

        tk.Label(self, text='Dove crearla', **lab).grid(row=2, column=0, sticky='w')
        tk.Entry(self, textvariable=self.posizione, font=F, width=34).grid(row=3, column=0, sticky='we', pady=(2, 10))
        tk.Button(self, text='Sfoglia…', font=F, command=self.sfoglia).grid(row=3, column=1, padx=(6, 0), pady=(2, 10))

        tk.Label(self, text='Colore', **lab).grid(row=4, column=0, sticky='w')
        pal = tk.Frame(self, bg='#1E1E24'); pal.grid(row=5, column=0, columnspan=2, sticky='w', pady=(4, 4))
        for i, (n, c) in enumerate(COLORI):
            tk.Button(pal, bg=c, activebackground=c, width=3, height=1, relief='flat', cursor='hand2',
                      command=lambda c=c: self.scegli(c)).grid(row=i // 6, column=i % 6, padx=3, pady=3)
        tk.Button(self, text='Altro colore…', font=F, command=self.personalizzato).grid(row=6, column=0, sticky='w', pady=(2, 8))

        self.anteprima = tk.Label(self, bg='#1E1E24'); self.anteprima.grid(row=0, column=2, rowspan=7, padx=(18, 0))

        az = tk.Frame(self, bg='#1E1E24'); az.grid(row=7, column=0, columnspan=3, sticky='we', pady=(8, 0))
        tk.Button(az, text='Crea cartella', font=B, bg='#43A047', fg='white', relief='flat', padx=12, pady=6,
                  command=self.crea).pack(side='left')
        tk.Button(az, text='Colora cartella esistente…', font=F, padx=10, pady=6, command=self.colora_esistente).pack(side='left', padx=8)
        tk.Button(az, text='Togli colore…', font=F, padx=10, pady=6, command=self.rimuovi).pack(side='left')
        self.scegli(self.colore.get())

    def scegli(self, c):
        self.colore.set(c)
        from PIL import ImageTk
        self._img = ImageTk.PhotoImage(disegna_cartella(c, 128))
        self.anteprima.configure(image=self._img)

    def personalizzato(self):
        c = colorchooser.askcolor(color=self.colore.get(), title='Scegli un colore')[1]
        if c: self.scegli(c)

    def sfoglia(self):
        d = filedialog.askdirectory(initialdir=self.posizione.get(), title='Dove creare la cartella')
        if d: self.posizione.set(os.path.normpath(d))

    def crea(self):
        nome = self.nome.get().strip()
        if not nome or any(ch in nome for ch in '\\/:*?"<>|'):
            messagebox.showerror('Nome non valido', 'Scrivi un nome senza questi caratteri: \\ / : * ? " < > |'); return
        p = os.path.join(self.posizione.get(), nome)
        if os.path.exists(p) and not messagebox.askyesno('Esiste già', f'"{nome}" esiste già. La coloro?'):
            return
        try:
            colora(p, self.colore.get())
        except Exception as e:
            messagebox.showerror('Errore', str(e)); return
        if messagebox.askyesno('Fatto!', f'Cartella creata:\n{p}\n\nVuoi aprirla?'):
            os.startfile(p)

    def colora_esistente(self):
        d = filedialog.askdirectory(title='Scegli la cartella da colorare')
        if d:
            colora(os.path.normpath(d), self.colore.get())
            messagebox.showinfo('Fatto!', f'Cartella colorata:\n{os.path.normpath(d)}\n\n'
                                'Se non vedi subito il colore, premi F5 in Esplora File.')

    def rimuovi(self):
        d = filedialog.askdirectory(title='Scegli la cartella a cui togliere il colore')
        if d:
            togli_colore(os.path.normpath(d))
            messagebox.showinfo('Fatto!', 'Colore tolto: la cartella è tornata normale.')


if __name__ == '__main__':
    App().mainloop()
