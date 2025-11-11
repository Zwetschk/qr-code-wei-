# 🚀 Deployment-Anleitung

Diese Anleitung zeigt Ihnen, wie Sie die QR-Code-Extraktor-App online bereitstellen können.

## 📦 Streamlit Cloud (Empfohlen - Kostenlos)

### Schritt 1: Repository auf GitHub erstellen

1. Gehen Sie zu [github.com](https://github.com)
2. Klicken Sie auf "New repository"
3. Name: `qr-code-extraktor`
4. Erstellen Sie das Repository
5. Laden Sie alle Dateien hoch (`app.py`, `requirements.txt`, `README.md`)

### Schritt 2: Auf Streamlit Cloud deployen

1. Gehen Sie zu [share.streamlit.io](https://share.streamlit.io)
2. Melden Sie sich mit GitHub an
3. Klicken Sie auf "New app"
4. Wählen Sie Ihr Repository aus
5. Main file: `app.py`
6. Klicken Sie auf "Deploy"

### Fertig! 🎉

Ihre App ist jetzt online unter: `https://IHR-USERNAME-qr-code-extraktor.streamlit.app`

## Alternative: Docker

Erstellen Sie eine `Dockerfile`:

```dockerfile
FROM python:3.9-slim
WORKDIR /app
RUN apt-get update && apt-get install -y libzbar0
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
EXPOSE 8501
CMD ["streamlit", "run", "app.py"]
```

Dann: `docker build -t qr-app . && docker run -p 8501:8501 qr-app`
