# FolderPop

Colora le tue cartelle Windows con un clic. Creato da MrDylan.

![Icona](assets/FolderPop.png)

Scarica FolderPop.exe dalla sezione Releases e aprilo. Non richiede Python.

- Crea cartelle colorate
- Colora cartelle esistenti
- Scegli tra 12 colori o una tinta personalizzata
- Rimuovi il colore

L'app salva un'icona e desktop.ini nella cartella scelta. Conserva una copia del desktop.ini preesistente quando applica il colore per la prima volta. Richiede Windows e permessi di scrittura nella cartella. L'eseguibile non è firmato digitalmente.

## Compilazione

Installa le dipendenze da requirements-build.txt, quindi esegui

```powershell
python -m PyInstaller --noconfirm --onefile --windowed --name FolderPop --icon assets/FolderPop.ico --add-data "assets;assets" folderpop.py
```
