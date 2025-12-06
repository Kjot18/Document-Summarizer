# Smart Document Summarizer for Jira/Confluence

A powerful tool that automatically summarizes long Jira tickets, Confluence pages, and other documents into concise, easy-to-read summaries. Built with AI/NLP technology using Hugging Face Transformers.

## Features

- **Intelligent Summarization**: Uses BART (Bidirectional and Auto-Regressive Transformers) model for high-quality text summarization
- **Multiple Input Methods**: Paste text directly or provide Jira/Confluence URLs
- **Key Information Extraction**:
  - **Key Tasks**: Automatically identifies action items and tasks
  - **Decisions**: Extracts important decisions from documents
  - **Deadlines**: Finds and highlights dates and deadlines
- **Modern UI**: Beautiful, responsive React frontend
- **RESTful API**: Flask backend with CORS support

## Project Structure

```
Document-Summarizer/
├── backend/
│   ├── app.py              # Flask API server
│   └── requirements.txt    # Python dependencies
├── frontend/
│   ├── public/
│   │   └── index.html
│   ├── src/
│   │   ├── App.js         # Main React component
│   │   ├── App.css        # Styles
│   │   ├── index.js       # React entry point
│   │   └── index.css      # Global styles
│   └── package.json       # Node.js dependencies
└── README.md
```

## Prerequisites

- Python 3.8 or higher
- Node.js 14 or higher
- npm or yarn

## Installation

### Backend Setup

1. Navigate to the backend directory:
```bash
cd backend
```

2. Create a virtual environment (recommended):
```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install Python dependencies:
```bash
pip install -r requirements.txt
```

**Note**: The first time you run the application, Hugging Face will download the BART model (~1.6GB). This is a one-time download.

### Frontend Setup

1. Navigate to the frontend directory:
```bash
cd frontend
```

2. Install Node.js dependencies:
```bash
npm install
```

## Running the Application

### Start the Backend Server

From the `backend` directory:
```bash
python app.py
```

The API server will start on `http://localhost:5000`

### Start the Frontend Development Server

From the `frontend` directory:
```bash
npm start
```

The React app will start on `http://localhost:3000` and automatically open in your browser.

## Usage

1. **Open the application** in your browser (usually `http://localhost:3000`)

2. **Choose input method**:
   - **Paste Text**: Directly paste your document content
   - **Jira/Confluence URL**: Enter a URL (requires API configuration for full functionality)

3. **Configure options** (optional):
   - Check/uncheck boxes to include/exclude:
     - Key Tasks
     - Decisions
     - Deadlines

4. **Click "Generate Summary"** to process your document

5. **View results**:
   - Main summary in a highlighted box
   - Extracted tasks, decisions, and deadlines in separate sections

## API Endpoints

### `POST /summarize`
Summarizes the provided text.

**Request Body**:
```json
{
  "text": "Your long document text here...",
  "include_tasks": true,
  "include_decisions": true,
  "include_deadlines": true
}
```

**Response**:
```json
{
  "summary": "Condensed summary of the document...",
  "tasks": ["Task 1", "Task 2"],
  "decisions": ["Decision 1", "Decision 2"],
  "deadlines": ["12/31/2024"]
}
```

### `POST /extract-url`
Extracts text from Jira/Confluence URLs (placeholder - requires API configuration).

### `GET /health`
Health check endpoint to verify the server and model status.

## Technology Stack

### Backend
- **Flask**: Web framework for the REST API
- **Hugging Face Transformers**: BART-large-cnn model for summarization
- **PyTorch**: Deep learning framework
- **Flask-CORS**: Cross-origin resource sharing support

### Frontend
- **React**: UI framework
- **Axios**: HTTP client for API calls
- **CSS3**: Modern styling with gradients and animations

## Future Enhancements

- **Jira/Confluence API Integration**: Direct integration with Atlassian APIs for automatic content extraction
- **Browser Extension**: Chrome/Firefox extension for one-click summarization
- **Multiple Model Support**: Allow users to choose between different summarization models
- **Export Options**: Export summaries as PDF, Markdown, or copy to clipboard
- **History**: Save and manage previous summaries
- **Batch Processing**: Summarize multiple documents at once

## Performance Notes

- The BART model requires significant memory (~2GB RAM)
- First summarization may take longer as the model loads
- For very long documents (>1024 tokens), the text is automatically chunked and processed

## Troubleshooting

### Model Download Issues
If the model fails to download, you can manually download it:
```python
from transformers import pipeline
summarizer = pipeline("summarization", model="facebook/bart-large-cnn")
```

### Port Conflicts
If port 5000 is in use, modify `app.py`:
```python
app.run(debug=True, host='0.0.0.0', port=5001)  # Change port
```

If port 3000 is in use, React will automatically suggest an alternative port.

### CORS Issues
If you encounter CORS errors, ensure `flask-cors` is installed and the backend is running.

## License

This project is open source and available for educational and commercial use.

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

