from flask import Flask, request, jsonify
from flask_cors import CORS
from transformers import pipeline
import re
from datetime import datetime
import logging

app = Flask(__name__)
CORS(app)

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize the summarization pipeline
# Using facebook/bart-large-cnn which is optimized for summarization
try:
    summarizer = pipeline("summarization", model="facebook/bart-large-cnn", device=-1)
    logger.info("Summarization model loaded successfully")
except Exception as e:
    logger.error(f"Error loading model: {e}")
    summarizer = None

def extract_tasks(text):
    """Extract tasks/action items from text"""
    # Look for common task patterns
    task_patterns = [
        r'(?:TODO|TASK|ACTION|NEED TO|MUST|SHOULD):\s*(.+?)(?:\n|$)',
        r'[-•*]\s*(?:\[ \]|\[x\]|\[X\])?\s*(.+?)(?:\n|$)',
        r'(?:^|\n)\s*\d+[\.\)]\s*(.+?)(?:\n|$)',
    ]
    
    tasks = []
    for pattern in task_patterns:
        matches = re.finditer(pattern, text, re.MULTILINE | re.IGNORECASE)
        for match in matches:
            task = match.group(1).strip()
            if len(task) > 10:  # Filter out very short matches
                tasks.append(task)
    
    return list(set(tasks))[:10]  # Return unique tasks, max 10

def extract_decisions(text):
    """Extract decisions from text"""
    decision_keywords = [
        r'decided to',
        r'decision:',
        r'we will',
        r'we decided',
        r'conclusion:',
        r'resolved:',
        r'chosen:',
    ]
    
    decisions = []
    sentences = re.split(r'[.!?]\s+', text)
    
    for sentence in sentences:
        for keyword in decision_keywords:
            if re.search(keyword, sentence, re.IGNORECASE):
                decision = sentence.strip()
                if len(decision) > 20:
                    decisions.append(decision)
                    break
    
    return decisions[:5]  # Max 5 decisions

def extract_deadlines(text):
    """Extract deadlines and dates from text"""
    # Date patterns
    date_patterns = [
        r'(?:deadline|due date|by|before|on):\s*(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})',
        r'(?:deadline|due date|by|before|on):\s*([A-Z][a-z]+\s+\d{1,2},?\s+\d{4})',
        r'(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})',
    ]
    
    deadlines = []
    for pattern in date_patterns:
        matches = re.finditer(pattern, text, re.IGNORECASE)
        for match in matches:
            date_str = match.group(1).strip()
            deadlines.append(date_str)
    
    return list(set(deadlines))[:5]  # Unique deadlines, max 5

def chunk_text(text, max_length=1024):
    """Split text into chunks that fit within model's max length"""
    words = text.split()
    chunks = []
    current_chunk = []
    current_length = 0
    
    for word in words:
        word_length = len(word) + 1  # +1 for space
        if current_length + word_length > max_length:
            if current_chunk:
                chunks.append(' '.join(current_chunk))
            current_chunk = [word]
            current_length = word_length
        else:
            current_chunk.append(word)
            current_length += word_length
    
    if current_chunk:
        chunks.append(' '.join(current_chunk))
    
    return chunks

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'model_loaded': summarizer is not None
    })

@app.route('/summarize', methods=['POST'])
def summarize():
    """Main summarization endpoint"""
    try:
        data = request.get_json()
        
        if not data or 'text' not in data:
            return jsonify({'error': 'Missing text field'}), 400
        
        text = data['text'].strip()
        
        if not text:
            return jsonify({'error': 'Text cannot be empty'}), 400
        
        if len(text) < 50:
            return jsonify({
                'summary': text,
                'message': 'Text is too short to summarize'
            })
        
        # Extract optional features
        include_tasks = data.get('include_tasks', True)
        include_decisions = data.get('include_decisions', True)
        include_deadlines = data.get('include_deadlines', True)
        
        result = {
            'summary': '',
            'tasks': [],
            'decisions': [],
            'deadlines': []
        }
        
        # Summarize the text
        if summarizer:
            # Handle long texts by chunking
            if len(text) > 1024:
                chunks = chunk_text(text, max_length=1024)
                summaries = []
                
                for chunk in chunks:
                    try:
                        chunk_summary = summarizer(
                            chunk,
                            max_length=150,
                            min_length=30,
                            do_sample=False
                        )[0]['summary_text']
                        summaries.append(chunk_summary)
                    except Exception as e:
                        logger.error(f"Error summarizing chunk: {e}")
                        summaries.append(chunk[:200] + "...")
                
                # Combine chunk summaries
                combined_text = ' '.join(summaries)
                if len(combined_text) > 1024:
                    final_summary = summarizer(
                        combined_text,
                        max_length=200,
                        min_length=50,
                        do_sample=False
                    )[0]['summary_text']
                else:
                    final_summary = combined_text
                
                result['summary'] = final_summary
            else:
                try:
                    summary = summarizer(
                        text,
                        max_length=200,
                        min_length=50,
                        do_sample=False
                    )[0]['summary_text']
                    result['summary'] = summary
                except Exception as e:
                    logger.error(f"Error summarizing: {e}")
                    # Fallback: return first 200 words
                    words = text.split()[:200]
                    result['summary'] = ' '.join(words) + "..."
        else:
            # Fallback if model not loaded
            words = text.split()[:200]
            result['summary'] = ' '.join(words) + "..."
            result['message'] = 'Model not loaded, returning truncated text'
        
        # Extract optional features
        if include_tasks:
            result['tasks'] = extract_tasks(text)
        
        if include_decisions:
            result['decisions'] = extract_decisions(text)
        
        if include_deadlines:
            result['deadlines'] = extract_deadlines(text)
        
        return jsonify(result)
    
    except Exception as e:
        logger.error(f"Error in summarize endpoint: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/extract-url', methods=['POST'])
def extract_url():
    """Extract text from Jira/Confluence URL (placeholder - would need actual API integration)"""
    try:
        data = request.get_json()
        
        if not data or 'url' not in data:
            return jsonify({'error': 'Missing url field'}), 400
        
        url = data['url']
        
        # This is a placeholder - in production, you would:
        # 1. Parse the URL to determine if it's Jira or Confluence
        # 2. Use Atlassian REST API to fetch the content
        # 3. Extract the text from the API response
        
        # For now, return a message indicating this needs API credentials
        return jsonify({
            'message': 'URL extraction requires Atlassian API credentials',
            'url': url,
            'note': 'Please paste the document text directly, or configure Jira/Confluence API credentials'
        })
    
    except Exception as e:
        logger.error(f"Error in extract-url endpoint: {e}")
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)

