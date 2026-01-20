# OCR Image Processor with Gemini 2.5

An advanced Optical Character Recognition (OCR) application that leverages Google's Gemini 2.5 Flash model to extract text from images. Built with Streamlit for an intuitive web interface.

## Features

- **Multi-image upload**: Process multiple images simultaneously
- **Advanced OCR**: Powered by Google's Gemini 2.5 Flash model for accurate text extraction
- **Markdown formatting**: Extracted text is formatted in markdown with proper headings and structure
- **PDF export**: Export all extracted text to a well-formatted PDF document
- **Responsive UI**: Clean, user-friendly interface with drag-and-drop functionality
- **Real-time preview**: View extracted text alongside original images

## Prerequisites

- Python 3.8 or higher
- Google Gemini API Key

## Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd gemini_ocr
```

2. Install required packages:
```bash
pip install -r requirements.txt
```

3. Set up environment variables:
```bash
cp .env.example .env
```

4. Add your Gemini API key to the `.env` file:
```env
GEMINI_API_KEY=your_api_key_here
```

## Usage

Run the application:
```bash
streamlit run app.py
```

The application will open in your default browser at `http://localhost:8501`.

### Steps to use:

1. Upload one or more images (supports TIFF, TIF, JPG, JPEG, PNG formats)
2. Select the images you want to process
3. Click "Process Selected Image(s)" to extract text using Gemini
4. View the extracted text in the right panel
5. Export all results to a PDF document if needed

## Supported File Formats

- TIFF / TIF
- JPG / JPEG
- PNG

## Configuration

The application uses the following environment variable:

- `GEMINI_API_KEY`: Your Google Gemini API key for authentication

## Technical Details

- **Backend**: Python with Streamlit framework
- **OCR Engine**: Google Gemini 2.5 Flash model
- **Text Processing**: Markdown conversion and HTML parsing
- **PDF Generation**: ReportLab library for PDF creation
- **UI Framework**: Streamlit with custom CSS styling

## Dependencies

The application relies on the following key libraries:

- `streamlit`: Web framework for the UI
- `google-genai`: Google's Generative AI SDK
- `Pillow`: Image processing
- `reportlab`: PDF generation
- `markdown`: Markdown to HTML conversion
- `beautifulsoup4`: HTML parsing
- `python-dotenv`: Environment variable management

## API Integration

The application integrates with Google's Gemini API using the new GenAI SDK. It sends images to the Gemini 2.5 Flash model with a specific prompt to extract text while preserving formatting and layout structure.

## Export Functionality

Extracted text can be exported to PDF format with:
- Proper heading hierarchies preserved
- Formatted text (bold, italic)
- Organized sections for each processed image
- Professional document styling

## Troubleshooting

- Ensure your GEMINI_API_KEY is correctly set in the .env file
- Check that image files are in supported formats
- Verify internet connectivity for API calls to Gemini
- Make sure all dependencies are properly installed

## License

This project is open source and available under the MIT License.