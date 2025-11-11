import streamlit as st
import fitz  # PyMuPDF
import io
from PIL import Image
from pyzbar import pyzbar
import pandas as pd
from docx import Document
import os
import tempfile
from pathlib import Path
import zipfile

# Seitenkonfiguration
st.set_page_config(
    page_title="QR-Code Extraktor",
    page_icon="📱",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS für besseres Design
st.markdown("""
    <style>
    .main {
        padding: 2rem;
    }
    .stButton>button {
        width: 100%;
        background-color: #4CAF50;
        color: white;
        font-weight: bold;
    }
    .success-box {
        padding: 1rem;
        border-radius: 0.5rem;
        background-color: #d4edda;
        border: 1px solid #c3e6cb;
        color: #155724;
        margin: 1rem 0;
    }
    .info-box {
        padding: 1rem;
        border-radius: 0.5rem;
        background-color: #d1ecf1;
        border: 1px solid #bee5eb;
        color: #0c5460;
        margin: 1rem 0;
    }
    </style>
""", unsafe_allow_html=True)

def pdf_to_images(pdf_path, zoom=4):
    """Konvertiert PDF-Seiten in hochauflösende Bilder"""
    doc = fitz.open(pdf_path)
    images = []
    progress_bar = st.progress(0)
    status_text = st.empty()
    
    for page_num in range(len(doc)):
        status_text.text(f"Verarbeite Seite {page_num + 1} von {len(doc)}...")
        page = doc.load_page(page_num)
        mat = fitz.Matrix(zoom, zoom)
        pix = page.get_pixmap(matrix=mat)
        img_data = pix.tobytes("png")
        img = Image.open(io.BytesIO(img_data))
        images.append((page_num + 1, img))
        progress_bar.progress((page_num + 1) / len(doc))
    
    doc.close()
    progress_bar.empty()
    status_text.empty()
    return images

def detect_qr_codes(image):
    """Erkennt QR-Codes in einem Bild und extrahiert URLs (inkl. invertierte QR-Codes)"""
    try:
        urls = []
        found_codes = set()  # Um Duplikate zu vermeiden
        
        # Liste von Bildverarbeitungstechniken
        image_variants = [
            ("Original", image),
        ]
        
        # 1. Invertiertes Bild (für weiße QR-Codes auf dunklem Hintergrund)
        from PIL import ImageOps
        inverted = ImageOps.invert(image.convert('RGB'))
        image_variants.append(("Invertiert", inverted))
        
        # 2. Graustufen mit erhöhtem Kontrast
        from PIL import ImageEnhance
        grayscale = image.convert('L')
        enhancer = ImageEnhance.Contrast(grayscale)
        high_contrast = enhancer.enhance(2.0)
        image_variants.append(("Hoher Kontrast", high_contrast))
        
        # 3. Invertiertes Graustufen mit hohem Kontrast
        inverted_gray = ImageOps.invert(grayscale)
        enhancer_inv = ImageEnhance.Contrast(inverted_gray)
        inverted_high_contrast = enhancer_inv.enhance(2.0)
        image_variants.append(("Invertiert + Kontrast", inverted_high_contrast))
        
        # 4. Binärisierung (Schwellwert)
        import numpy as np
        img_array = np.array(grayscale)
        threshold = 128
        binary = Image.fromarray(((img_array > threshold) * 255).astype(np.uint8))
        image_variants.append(("Binär", binary))
        
        # 5. Invertierte Binärisierung
        binary_inv = Image.fromarray(((img_array <= threshold) * 255).astype(np.uint8))
        image_variants.append(("Binär invertiert", binary_inv))
        
        # Versuche QR-Code-Erkennung mit allen Varianten
        for variant_name, img_variant in image_variants:
            decoded_objects = pyzbar.decode(img_variant)
            for obj in decoded_objects:
                if obj.type == 'QRCODE':
                    url = obj.data.decode('utf-8')
                    # Verwende URL als Schlüssel, um Duplikate zu vermeiden
                    if url not in found_codes:
                        found_codes.add(url)
                        bbox = obj.rect
                        urls.append({
                            'url': url,
                            'bbox': (bbox.left, bbox.top, bbox.left + bbox.width, bbox.top + bbox.height),
                            'detection_method': variant_name
                        })
        
        return urls
    except Exception as e:
        st.error(f"Fehler bei QR-Code Erkennung: {e}")
        return []

def scale_bbox(bbox, zoom_factor):
    """Skaliert die Bounding Box Koordinaten zurück zur originalen PDF-Größe"""
    return (
        bbox[0] / zoom_factor,
        bbox[1] / zoom_factor,
        bbox[2] / zoom_factor,
        bbox[3] / zoom_factor
    )

def add_links_to_pdf(pdf_path, qr_data_list, output_pdf, zoom_factor=4):
    """Fügt anklickbare Links zu den QR-Codes in der PDF hinzu"""
    try:
        doc = fitz.open(pdf_path)
        
        # Gruppiere QR-Codes nach Seiten
        pages_qr = {}
        for item in qr_data_list:
            page_num = item['page']
            if page_num not in pages_qr:
                pages_qr[page_num] = []
            pages_qr[page_num].append(item)
        
        # Füge Links für jede Seite hinzu
        for page_num, qr_items in pages_qr.items():
            page = doc[page_num - 1]
            for item in qr_items:
                scaled_bbox = scale_bbox(item['bbox'], zoom_factor)
                rect = fitz.Rect(scaled_bbox)
                link = {
                    "kind": fitz.LINK_URI,
                    "from": rect,
                    "uri": item['url']
                }
                page.insert_link(link)
        
        doc.save(output_pdf)
        doc.close()
        return True
    except Exception as e:
        st.error(f"Fehler beim Hinzufügen von Links: {e}")
        return False

def export_to_csv(qr_data_list, filename):
    """Exportiert QR-Code Daten als CSV"""
    try:
        df = pd.DataFrame(qr_data_list)
        df.to_csv(filename, index=False, encoding='utf-8-sig')
        return True
    except Exception as e:
        st.error(f"Fehler beim CSV-Export: {e}")
        return False

def export_to_excel(qr_data_list, filename):
    """Exportiert QR-Code Daten als Excel"""
    try:
        df = pd.DataFrame(qr_data_list)
        df.to_excel(filename, index=False)
        return True
    except Exception as e:
        st.error(f"Fehler beim Excel-Export: {e}")
        return False

def export_to_docx(qr_data_list, filename):
    """Exportiert QR-Code Daten als Word-Dokument"""
    try:
        doc = Document()
        doc.add_heading('QR-Code Extraktionsbericht', 0)
        doc.add_paragraph(f'Gesamtzahl gefundener QR-Codes: {len(qr_data_list)}')
        doc.add_paragraph('')
        
        if qr_data_list:
            table = doc.add_table(rows=1, cols=3)
            table.style = 'Table Grid'
            
            hdr_cells = table.rows[0].cells
            hdr_cells[0].text = 'Seite'
            hdr_cells[1].text = 'URL'
            hdr_cells[2].text = 'Position (x, y, width, height)'
            
            for item in qr_data_list:
                row_cells = table.add_row().cells
                row_cells[0].text = str(item['page'])
                row_cells[1].text = item['url']
                bbox = item['bbox']
                row_cells[2].text = f"({bbox[0]:.1f}, {bbox[1]:.1f}, {bbox[2]-bbox[0]:.1f}, {bbox[3]-bbox[1]:.1f})"
        
        doc.save(filename)
        return True
    except Exception as e:
        st.error(f"Fehler beim DOCX-Export: {e}")
        return False

def process_pdf(pdf_file):
    """Hauptfunktion zur Verarbeitung der PDF"""
    with tempfile.TemporaryDirectory() as temp_dir:
        # Speichere hochgeladene PDF temporär
        pdf_path = os.path.join(temp_dir, "input.pdf")
        with open(pdf_path, "wb") as f:
            f.write(pdf_file.getbuffer())
        
        # Dateinamen für Ausgaben
        pdf_name = Path(pdf_file.name).stem
        output_pdf = os.path.join(temp_dir, f"{pdf_name}_mit_links.pdf")
        csv_file = os.path.join(temp_dir, f"{pdf_name}_qr_codes.csv")
        excel_file = os.path.join(temp_dir, f"{pdf_name}_qr_codes.xlsx")
        docx_file = os.path.join(temp_dir, f"{pdf_name}_qr_codes.docx")
        
        # Schritt 1: PDF in Bilder konvertieren
        with st.spinner("Konvertiere PDF-Seiten zu Bildern..."):
            images = pdf_to_images(pdf_path, zoom=4)
            st.success(f"✅ {len(images)} Seiten konvertiert")
        
        # Schritt 2: QR-Codes erkennen
        qr_data_list = []
        with st.spinner("Suche nach QR-Codes..."):
            for page_num, img in images:
                qrs = detect_qr_codes(img)
                for qr in qrs:
                    qr_data_list.append({
                        'page': page_num,
                        'url': qr['url'],
                        'bbox': qr['bbox']
                    })
        
        if len(qr_data_list) == 0:
            st.warning("⚠️ Keine QR-Codes gefunden!")
            return None
        
        st.success(f"✅ {len(qr_data_list)} QR-Codes gefunden!")
        
        # Schritt 3: Links zur PDF hinzufügen
        with st.spinner("Füge anklickbare Links zur PDF hinzu..."):
            if add_links_to_pdf(pdf_path, qr_data_list, output_pdf):
                st.success("✅ PDF mit anklickbaren QR-Codes erstellt")
        
        # Schritt 4: Export in verschiedene Formate
        with st.spinner("Exportiere Ergebnisse..."):
            export_to_csv(qr_data_list, csv_file)
            export_to_excel(qr_data_list, excel_file)
            export_to_docx(qr_data_list, docx_file)
        
        # Erstelle ZIP-Datei mit allen Ergebnissen
        zip_path = os.path.join(temp_dir, f"{pdf_name}_ergebnisse.zip")
        with zipfile.ZipFile(zip_path, 'w') as zipf:
            zipf.write(output_pdf, os.path.basename(output_pdf))
            zipf.write(csv_file, os.path.basename(csv_file))
            zipf.write(excel_file, os.path.basename(excel_file))
            zipf.write(docx_file, os.path.basename(docx_file))
        
        # Lese Dateien für Download
        with open(output_pdf, "rb") as f:
            pdf_data = f.read()
        with open(csv_file, "rb") as f:
            csv_data = f.read()
        with open(excel_file, "rb") as f:
            excel_data = f.read()
        with open(docx_file, "rb") as f:
            docx_data = f.read()
        with open(zip_path, "rb") as f:
            zip_data = f.read()
        
        return {
            'qr_data': qr_data_list,
            'pdf': pdf_data,
            'csv': csv_data,
            'excel': excel_data,
            'docx': docx_data,
            'zip': zip_data,
            'pdf_name': pdf_name
        }

# Hauptanwendung
def main():
    # Header
    st.title("📱 QR-Code Extraktor für PDF-Dateien")
    st.markdown("---")
    
    # Sidebar mit Informationen
    with st.sidebar:
        st.header("ℹ️ Über diese App")
        st.markdown("""
        Diese Anwendung:
        - 🔍 Scannt PDF-Dateien nach QR-Codes
        - 🎨 Erkennt auch **invertierte QR-Codes** (weiß auf farbigem Hintergrund)
        - 🔗 Erstellt eine neue PDF mit anklickbaren Links
        - 📊 Exportiert Ergebnisse in CSV, Excel und Word
        - 📦 Stellt alle Dateien als ZIP zum Download bereit
        
        ### 📋 Anleitung:
        1. Laden Sie eine PDF-Datei hoch
        2. Warten Sie auf die Verarbeitung
        3. Laden Sie die Ergebnisse herunter
        
        ### 🔧 Technische Details:
        - Hochauflösende Bildkonvertierung (4x Zoom)
        - Mehrfache Bildvorverarbeitung (Inversion, Kontrast, Binärisierung)
        - Automatische QR-Code-Positionserkennung
        - Unterstützt mehrere Seiten
        - Erkennt Standard- und invertierte QR-Codes
        """)
        
        st.markdown("---")
        st.markdown("**Entwickelt mit:**")
        st.markdown("🐍 Python | 🎈 Streamlit | 📄 PyMuPDF")
    
    # Hauptbereich
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.subheader("📤 PDF-Datei hochladen")
        uploaded_file = st.file_uploader(
            "Wählen Sie eine PDF-Datei mit QR-Codes",
            type=['pdf'],
            help="Laden Sie eine PDF-Datei hoch, die QR-Codes enthält"
        )
    
    with col2:
        st.subheader("📊 Statistiken")
        if 'results' in st.session_state and st.session_state.results:
            st.metric("Gefundene QR-Codes", len(st.session_state.results['qr_data']))
            st.metric("Verarbeitete Datei", st.session_state.results['pdf_name'])
    
    if uploaded_file is not None:
        st.markdown("---")
        
        # Verarbeite PDF
        if st.button("🚀 QR-Codes extrahieren", type="primary"):
            with st.spinner("Verarbeite PDF..."):
                results = process_pdf(uploaded_file)
                
                if results:
                    st.session_state.results = results
                    st.balloons()
        
        # Zeige Ergebnisse
        if 'results' in st.session_state and st.session_state.results:
            results = st.session_state.results
            
            st.markdown("---")
            st.subheader("✅ Verarbeitung abgeschlossen!")
            
            # Zeige QR-Code-Daten in Tabelle
            st.markdown("### 📋 Gefundene QR-Codes:")
            df = pd.DataFrame(results['qr_data'])
            # Prüfe ob 'detection_method' vorhanden ist (neue Version)
            if 'detection_method' in df.columns:
                df_display = df[['page', 'url', 'detection_method']].copy()
                df_display.columns = ['Seite', 'URL', 'Erkennungsmethode']
            else:
                df_display = df[['page', 'url']].copy()
                df_display.columns = ['Seite', 'URL']
            st.dataframe(df_display, use_container_width=True)
            
            # Download-Buttons
            st.markdown("### 📥 Downloads:")
            
            col1, col2, col3, col4, col5 = st.columns(5)
            
            with col1:
                st.download_button(
                    label="📄 PDF mit Links",
                    data=results['pdf'],
                    file_name=f"{results['pdf_name']}_mit_links.pdf",
                    mime="application/pdf",
                    use_container_width=True
                )
            
            with col2:
                st.download_button(
                    label="📊 CSV-Datei",
                    data=results['csv'],
                    file_name=f"{results['pdf_name']}_qr_codes.csv",
                    mime="text/csv",
                    use_container_width=True
                )
            
            with col3:
                st.download_button(
                    label="📈 Excel-Datei",
                    data=results['excel'],
                    file_name=f"{results['pdf_name']}_qr_codes.xlsx",
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                    use_container_width=True
                )
            
            with col4:
                st.download_button(
                    label="📝 Word-Dokument",
                    data=results['docx'],
                    file_name=f"{results['pdf_name']}_qr_codes.docx",
                    mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                    use_container_width=True
                )
            
            with col5:
                st.download_button(
                    label="📦 Alle Dateien (ZIP)",
                    data=results['zip'],
                    file_name=f"{results['pdf_name']}_ergebnisse.zip",
                    mime="application/zip",
                    use_container_width=True
                )
    
    else:
        # Zeige Beispiel-Hinweis
        st.info("👆 Laden Sie eine PDF-Datei hoch, um zu beginnen")

if __name__ == "__main__":
    main()
