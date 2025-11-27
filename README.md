# pyStickyNotes

A simple yet useful desktop sticky notes app built with **Python** and **Tkinter**.  

![pyStickyNotes Demo](demo.png)

## ✨ Features
- Create multiple colorful sticky notes  
- Notes stay visible above all other windows  
- Drag notes around the screen by their title bar  
- Automatic saving and restoring of notes between sessions  
- System tray icon for quick access (new note, exit)  

## 🚀 Installation
```bash
# Clone the repository
git clone https://github.com/Heron4gf/pyStickyNotes.git
cd pyStickyNotes

# Install dependencies
pip install -r requirements.txt

# Run the app
python sticky_app.pyw
```

## 🔄 Auto‑Run on Startup (Windows)
If you want pyStickyNotes to start automatically when Windows boots:

1. Run **Windows + R** to open the *Run* dialog.  
2. Type `shell:startup` and press Enter — this opens the Startup folder.  
3. Create a shortcut to `sticky_app.pyw` (or the `.pyd` executable if you’ve packaged it).  
4. Place the shortcut inside the Startup folder.  

Now pyStickyNotes will launch automatically every time you log in.

## 🖊️ Usage
- Use the system tray icon (yellow sticky note) to create new notes or exit the app  
- Drag notes by their top bar to reposition them  
- Type directly into notes — changes are saved automatically  

## 📦 Requirements
- Python 3.x  
- See `requirements.txt` for dependencies  

## 📜 License
Licensed under the MIT License. See [LICENSE](LICENSE) for details.  

## 🤝 Contributing
Contributions are welcome! See [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines.  