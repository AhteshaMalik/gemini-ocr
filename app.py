import streamlit as st
from google import genai
from PIL import Image
import io
import os
from dotenv import load_dotenv
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.enums import TA_LEFT
import markdown
from bs4 import BeautifulSoup
import re

# Load environment variables
load_dotenv()

# Configure page
st.set_page_config(
    page_title="OCR Image Processor",
    page_icon="📄",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Custom CSS for better UI
st.markdown("""
    <style>
    .main {
        padding: 2rem;
    }
    .stButton>button {
        width: 100%;
        background-color: #4CAF50;
        color: white;
        padding: 0.5rem 1rem;
        border-radius: 5px;
        border: none;
        font-weight: bold;
    }
    .stButton>button:hover {
        background-color: #45a049;
    }
    .upload-section {
        border: 2px dashed #4CAF50;
        border-radius: 10px;
        padding: 2rem;
        text-align: center;
        background-color: #f8f9fa;
    }
    .image-card {
        border: 1px solid #ddd;
        border-radius: 8px;
        padding: 1rem;
        margin: 0.5rem;
        background-color: white;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }
    .success-box {
        padding: 1rem;
        border-radius: 5px;
        background-color: #d4edda;
        border: 1px solid #c3e6cb;
        color: #155724;
        margin: 1rem 0;
    }
    .error-box {
        padding: 1rem;
        border-radius: 5px;
        background-color: #f8d7da;
        border: 1px solid #f5c6cb;
        color: #721c24;
        margin: 1rem 0;
    }
    h1 {
        color: #2c3e50;
        text-align: center;
        padding: 1rem 0;
    }
    .stMarkdown {
        color: #2c3e50;
    }
    .stExpander {
        border-radius: 8px;
        background-color: white !important;
    }
    .stExpander > div {
        background-color: white !important;
    }
    .stExpander [data-testid="stMarkdownContainer"] {
        color: #000000 !important;
        background-color: white !important;
    }
    .stExpander p, .stExpander h1, .stExpander h2, .stExpander h3,
    .stExpander h4, .stExpander h5, .stExpander h6, .stExpander li,
    .stExpander span, .stExpander div {
        color: #000000 !important;
    }
    .element-container {
        background-color: transparent !important;
    }
    </style>
""", unsafe_allow_html=True)

# Initialize session state
if 'processed_images' not in st.session_state:
    st.session_state.processed_images = {}
if 'selected_images' not in st.session_state:
    st.session_state.selected_images = set()

def configure_gemini():
    """Configure Gemini API using new Google Gen AI SDK"""
    api_key = os.getenv('GEMINI_API_KEY')
    if not api_key:
        st.error("⚠️ GEMINI_API_KEY not found in .env file!")
        st.stop()
    
    # Create client with new SDK
    client = genai.Client(api_key=api_key)
    return client

def process_image_with_ocr(image, client):
    """Process image using Gemini for OCR with new SDK"""
    try:
        from google.genai import types
        
        # Convert PIL Image to bytes
        img_byte_arr = io.BytesIO()
        image.save(img_byte_arr, format='PNG')
        img_byte_arr = img_byte_arr.getvalue()
        
        prompt = """
        Please extract all text from this image using OCR.
        Format the output in markdown with appropriate headings, bold text, and structure.
        Preserve the layout and hierarchy of the text as much as possible.
        """
        
        # Use new SDK's generate_content method with types.Part.from_bytes
        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=[
                prompt,
                types.Part.from_bytes(
                    data=img_byte_arr,
                    mime_type='image/png'
                )
            ]
        )
        
        return response.text
    except Exception as e:
        return f"Error processing image: {str(e)}"

def markdown_to_pdf_content(markdown_text):
    """Convert markdown to PDF-friendly content with proper formatting"""
    # Convert markdown to HTML
    html = markdown.markdown(markdown_text)
    soup = BeautifulSoup(html, 'html.parser')

    styles = getSampleStyleSheet()

    # Create custom styles
    styles.add(ParagraphStyle(
        name='CustomHeading1',
        parent=styles['Heading1'],
        fontSize=18,
        textColor='#2c3e50',
        spaceAfter=12,
        spaceBefore=12,
        fontName='Helvetica-Bold'
    ))

    styles.add(ParagraphStyle(
        name='CustomHeading2',
        parent=styles['Heading2'],
        fontSize=16,
        textColor='#34495e',
        spaceAfter=10,
        spaceBefore=10,
        fontName='Helvetica-Bold'
    ))

    styles.add(ParagraphStyle(
        name='CustomHeading3',
        parent=styles['Heading3'],
        fontSize=14,
        textColor='#34495e',
        spaceAfter=8,
        spaceBefore=8,
        fontName='Helvetica-Bold'
    ))

    styles.add(ParagraphStyle(
        name='CustomBody',
        parent=styles['BodyText'],
        fontSize=11,
        textColor='#2c3e50',
        spaceAfter=6,
        alignment=TA_LEFT,
        fontName='Helvetica'
    ))

    story = []

    # Process HTML elements
    for element in soup.find_all(['h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'p', 'strong', 'em', 'li', 'ul', 'ol']):
        text = element.get_text().strip()
        if not text:
            continue

        # Handle different HTML tags
        if element.name == 'h1':
            story.append(Paragraph(text, styles['CustomHeading1']))
        elif element.name == 'h2':
            story.append(Paragraph(text, styles['CustomHeading2']))
        elif element.name in ['h3', 'h4', 'h5', 'h6']:
            story.append(Paragraph(text, styles['CustomHeading3']))
        elif element.name == 'strong':
            story.append(Paragraph(f'<b>{text}</b>', styles['CustomBody']))
        elif element.name == 'em':
            story.append(Paragraph(f'<i>{text}</i>', styles['CustomBody']))
        elif element.name in ['p', 'li']:
            # Handle bold and italic within paragraphs
            html_text = str(element)
            html_text = html_text.replace('<strong>', '<b>').replace('</strong>', '</b>')
            html_text = html_text.replace('<em>', '<i>').replace('</em>', '</i>')
            clean_text = BeautifulSoup(html_text, 'html.parser').get_text()

            # Re-apply formatting
            if '<b>' in html_text or '<i>' in html_text:
                formatted_text = html_text
                for tag in ['p', 'li', 'ul', 'ol']:
                    formatted_text = re.sub(f'<{tag}[^>]*>', '', formatted_text)
                    formatted_text = re.sub(f'</{tag}>', '', formatted_text)
                story.append(Paragraph(formatted_text.strip(), styles['CustomBody']))
            else:
                story.append(Paragraph(clean_text, styles['CustomBody']))

        story.append(Spacer(1, 0.1*inch))

    # If no elements were processed, add the raw text
    if not story:
        lines = markdown_text.split('\n')
        for line in lines:
            if line.strip():
                story.append(Paragraph(line.strip(), styles['CustomBody']))
                story.append(Spacer(1, 0.1*inch))

    return story

def export_to_pdf(texts_dict):
    """Export all texts to a single PDF with proper formatting"""
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter, topMargin=1*inch, bottomMargin=1*inch)

    story = []
    styles = getSampleStyleSheet()

    # Title style
    title_style = ParagraphStyle(
        name='Title',
        parent=styles['Heading1'],
        fontSize=24,
        textColor='#2c3e50',
        spaceAfter=30,
        alignment=1,  # Center
        fontName='Helvetica-Bold'
    )

    # Add title
    story.append(Paragraph("OCR Extracted Text", title_style))
    story.append(Spacer(1, 0.5*inch))

    # Add content from each image
    for idx, (img_name, md_text) in enumerate(texts_dict.items(), 1):
        # Add image separator
        separator_style = ParagraphStyle(
            name=f'Separator{idx}',
            parent=styles['Heading2'],
            fontSize=14,
            textColor='#4CAF50',
            spaceAfter=12,
            spaceBefore=12,
            fontName='Helvetica-Bold'
        )
        story.append(Paragraph(f"Image {idx}: {img_name}", separator_style))
        story.append(Spacer(1, 0.2*inch))

        # Add formatted content
        content = markdown_to_pdf_content(md_text)
        story.extend(content)

        # Add spacing between images
        if idx < len(texts_dict):
            story.append(Spacer(1, 0.5*inch))

    doc.build(story)
    buffer.seek(0)
    return buffer

# Main app
def main():
    st.title("📄 OCR Image Processor with Gemini 2.5")
    st.markdown("---")

    # Configure Gemini
    client = configure_gemini()

    # Main content
    col1, col2 = st.columns([1, 1])

    with col1:
        st.header("📤 Upload Images")
        uploaded_files = st.file_uploader(
            "Drag and drop images here",
            type=['tif', 'tiff', 'jpg', 'jpeg', 'png'],
            accept_multiple_files=True,
            help="Upload one or more images to process"
        )

        if uploaded_files:
            st.success(f"✅ {len(uploaded_files)} image(s) uploaded")

            # Display uploaded images with checkboxes
            st.subheader("Select images to process:")

            for idx, uploaded_file in enumerate(uploaded_files):
                col_check, col_img = st.columns([1, 4])

                with col_check:
                    is_selected = st.checkbox(
                        "Select",
                        key=f"select_{idx}_{uploaded_file.name}",
                        value=uploaded_file.name in st.session_state.selected_images
                    )

                    if is_selected:
                        st.session_state.selected_images.add(uploaded_file.name)
                    else:
                        st.session_state.selected_images.discard(uploaded_file.name)

                with col_img:
                    try:
                        image = Image.open(uploaded_file)
                        st.image(image, caption=uploaded_file.name, use_container_width=True)
                    except Exception as e:
                        st.error(f"Error loading {uploaded_file.name}: {str(e)}")

            # Process button
            st.markdown("---")
            selected_count = len(st.session_state.selected_images)

            if selected_count > 0:
                if st.button(f"🚀 Process {selected_count} Selected Image(s)", type="primary"):
                    with st.spinner("Processing images with Gemini 2.5 Flash..."):
                        progress_bar = st.progress(0)

                        for idx, uploaded_file in enumerate(uploaded_files):
                            if uploaded_file.name in st.session_state.selected_images:
                                try:
                                    # Reset file pointer
                                    uploaded_file.seek(0)
                                    image = Image.open(uploaded_file)
                                    markdown_text = process_image_with_ocr(image, client)
                                    st.session_state.processed_images[uploaded_file.name] = markdown_text
                                except Exception as e:
                                    st.error(f"Error processing {uploaded_file.name}: {str(e)}")

                            progress_bar.progress((idx + 1) / len(uploaded_files))

                        st.success("✅ Processing complete!")
            else:
                st.info("👆 Please select at least one image to process")

    with col2:
        st.header("📝 Extracted Text")

        if st.session_state.processed_images:
            # Display results
            for img_name, md_text in st.session_state.processed_images.items():
                with st.expander(f"📄 {img_name}", expanded=True):
                    st.markdown(md_text)

            # Export to PDF button
            st.markdown("---")
            if st.button("📥 Export All as PDF", type="primary"):
                try:
                    pdf_buffer = export_to_pdf(st.session_state.processed_images)
                    st.download_button(
                        label="⬇️ Download PDF",
                        data=pdf_buffer,
                        file_name="ocr_extracted_text.pdf",
                        mime="application/pdf",
                        type="primary"
                    )
                    st.success("✅ PDF ready for download!")
                except Exception as e:
                    st.error(f"Error creating PDF: {str(e)}")
        else:
            st.info("👈 Upload and process images to see extracted text here")

if __name__ == "__main__":
    main()