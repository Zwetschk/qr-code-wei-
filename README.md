# 📱 QR-Code Extraktor für PDF-Dateien

Eine moderne Web-Anwendung zum Extrahieren und Verarbeiten von QR-Codes aus PDF-Dateien.

## 🌟 Features

- 🔍 **Automatische QR-Code-Erkennung** in PDF-Dateien
- 🔗 **Anklickbare Links** - Erstellt eine neue PDF mit anklickbaren QR-Code-Links
- 📊 **Multi-Format-Export** - CSV, Excel und Word-Dokumente
- 📦 **ZIP-Download** - Alle Ergebnisse in einer Datei
- 🎨 **Moderne Benutzeroberfläche** mit Streamlit
- 📈 **Echtzeit-Fortschrittsanzeige**

## 🚀 Lokale Installation

### Voraussetzungen

- Python 3.9 oder höher
- pip (Python Package Manager)

### Installation

1. Repository klonen oder herunterladen:
```bash
cd qr-code-extraktor-web
```

2. Abhängigkeiten installieren:
```bash
pip install -r requirements.txt
```

3. Anwendung starten:
```bash
streamlit run app.py
```

Die Anwendung öffnet sich automatisch in Ihrem Browser unter `http://localhost:8501`

## 📋 Verwendung

1. **PDF hochladen**: Wählen Sie eine PDF-Datei mit QR-Codes
2. **Verarbeiten**: Klicken Sie auf "QR-Codes extrahieren"
3. **Herunterladen**: Laden Sie die Ergebnisse herunter:
   - PDF mit anklickbaren Links
   - CSV-Liste der QR-Codes
   - Excel-Tabelle
   - Word-Bericht
   - ZIP-Archiv mit allen Dateien

## 🌐 Online-Deployment

### Streamlit Cloud (Kostenlos)

1. **Repository auf GitHub hochladen**:
   - Erstellen Sie ein neues GitHub-Repository
   - Laden Sie alle Dateien hoch (`app.py`, `requirements.txt`, `README.md`)

2. **Auf Streamlit Cloud deployen**:
   - Gehen Sie zu [share.streamlit.io](https://share.streamlit.io)
   - Melden Sie sich mit GitHub an
   - Klicken Sie auf "New app"
   - Wählen Sie Ihr Repository aus
   - Setzen Sie `app.py` als Main file
   - Klicken Sie auf "Deploy"

3. **Fertig!** Ihre App ist jetzt online verfügbar

### Alternative Hosting-Optionen

- **Heroku**: Für mehr Kontrolle und Skalierbarkeit
- **Railway.app**: Moderne Alternative mit einfachem Deployment
- **PythonAnywhere**: Spezialisiert auf Python-Anwendungen
- **Docker**: Für containerisiertes Deployment

## 🔧 Technische Details

### Verwendete Bibliotheken

- **Streamlit**: Web-Framework für die Benutzeroberfläche
- **PyMuPDF (fitz)**: PDF-Verarbeitung und -Manipulation
- **Pillow (PIL)**: Bildverarbeitung
- **pyzbar**: QR-Code-Erkennung
- **pandas**: Datenverarbeitung und -export
- **python-docx**: Word-Dokument-Erstellung
- **openpyxl**: Excel-Datei-Export

### Verarbeitungsschritte

1. **PDF-zu-Bild-Konvertierung**: Jede Seite wird mit 4x Zoom in ein hochauflösendes Bild konvertiert
2. **QR-Code-Erkennung**: Die Bilder werden nach QR-Codes gescannt
3. **Position-Mapping**: Die QR-Code-Positionen werden zurück zur PDF-Größe skaliert
4. **Link-Einfügung**: Anklickbare Links werden an den QR-Code-Positionen eingefügt
5. **Multi-Format-Export**: Ergebnisse werden in verschiedene Formate exportiert

## 📝 Systemanforderungen

### Für lokale Ausführung:
- Python 3.9+
- 2 GB RAM (mindestens)
- Moderne Browser (Chrome, Firefox, Edge, Safari)

### Für Online-Deployment:
- GitHub-Account (für Streamlit Cloud)
- Oder Account bei anderem Hosting-Provider

## 🐛 Bekannte Einschränkungen

- **Große PDF-Dateien**: Sehr große PDFs (>100 MB) können länger dauern
- **QR-Code-Qualität**: Stark verzerrte oder beschädigte QR-Codes werden möglicherweise nicht erkannt
- **Speicher**: Bei vielen QR-Codes kann der Speicherverbrauch steigen

## 📄 Lizenz

Dieses Projekt steht unter der MIT-Lizenz.

## 🤝 Beitragen

Beiträge sind willkommen! Bitte erstellen Sie einen Pull Request oder öffnen Sie ein Issue.

## 📧 Support

Bei Fragen oder Problemen öffnen Sie bitte ein Issue im Repository.

---

**Entwickelt mit ❤️ und Python**
