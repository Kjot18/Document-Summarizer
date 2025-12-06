# Jira/Confluence API Integration Guide

This document explains how to extend the Document Summarizer to directly integrate with Jira and Confluence APIs for automatic content extraction.

## Overview

Currently, the `/extract-url` endpoint is a placeholder. To enable full Jira/Confluence integration, you'll need to:

1. Set up Atlassian API credentials
2. Implement URL parsing to identify Jira vs Confluence
3. Use the appropriate REST API to fetch content
4. Extract and clean the text from the API response

## Prerequisites

- Atlassian account with API access
- API token or OAuth credentials
- Base URL of your Atlassian instance (e.g., `https://yourcompany.atlassian.net`)

## Setting Up API Credentials

### Option 1: API Token (Recommended for Personal Use)

1. Go to https://id.atlassian.com/manage-profile/security/api-tokens
2. Create a new API token
3. Store it securely (use environment variables)

### Option 2: OAuth 2.0 (Recommended for Production)

Follow Atlassian's OAuth 2.0 guide for more secure authentication.

## Implementation Steps

### 1. Install Additional Dependencies

Add to `backend/requirements.txt`:
```
requests==2.31.0
beautifulsoup4==4.12.0
lxml==4.9.0
```

### 2. Environment Variables

Create a `.env` file in the `backend` directory:
```
ATLASSIAN_BASE_URL=https://yourcompany.atlassian.net
ATLASSIAN_EMAIL=your-email@example.com
ATLASSIAN_API_TOKEN=your-api-token
```

### 3. Update `app.py`

Add these functions and update the `/extract-url` endpoint:

```python
import os
import requests
from bs4 import BeautifulSoup
from dotenv import load_dotenv

load_dotenv()

ATLASSIAN_BASE_URL = os.getenv('ATLASSIAN_BASE_URL')
ATLASSIAN_EMAIL = os.getenv('ATLASSIAN_EMAIL')
ATLASSIAN_API_TOKEN = os.getenv('ATLASSIAN_API_TOKEN')

def parse_atlassian_url(url):
    """Parse Jira or Confluence URL and extract identifiers"""
    if 'jira' in url.lower() or '/browse/' in url:
        # Jira ticket URL format: https://domain.atlassian.net/browse/PROJ-123
        parts = url.split('/browse/')
        if len(parts) > 1:
            return {'type': 'jira', 'key': parts[-1].split('?')[0]}
    elif 'confluence' in url.lower() or '/pages/' in url or '/wiki/' in url:
        # Confluence page URL
        # Format varies, but typically contains page ID or space/page
        return {'type': 'confluence', 'url': url}
    return None

def fetch_jira_ticket(ticket_key):
    """Fetch Jira ticket content using REST API"""
    auth = (ATLASSIAN_EMAIL, ATLASSIAN_API_TOKEN)
    url = f"{ATLASSIAN_BASE_URL}/rest/api/3/issue/{ticket_key}"
    
    headers = {
        'Accept': 'application/json'
    }
    
    try:
        response = requests.get(url, auth=auth, headers=headers)
        response.raise_for_status()
        data = response.json()
        
        # Extract relevant fields
        text_parts = []
        
        # Summary
        if 'fields' in data and 'summary' in data['fields']:
            text_parts.append(f"Summary: {data['fields']['summary']}")
        
        # Description
        if 'fields' in data and 'description' in data['fields']:
            desc = data['fields']['description']
            if isinstance(desc, dict) and 'content' in desc:
                # ADF (Atlassian Document Format) - needs parsing
                text_parts.append(f"Description: {parse_adf_content(desc['content'])}")
            elif isinstance(desc, str):
                text_parts.append(f"Description: {desc}")
        
        # Comments
        comments_url = f"{ATLASSIAN_BASE_URL}/rest/api/3/issue/{ticket_key}/comment"
        comments_response = requests.get(comments_url, auth=auth, headers=headers)
        if comments_response.status_code == 200:
            comments_data = comments_response.json()
            if 'comments' in comments_data:
                text_parts.append("\nComments:")
                for comment in comments_data['comments']:
                    body = comment.get('body', {})
                    if isinstance(body, dict) and 'content' in body:
                        text_parts.append(parse_adf_content(body['content']))
                    elif isinstance(body, str):
                        text_parts.append(body)
        
        return '\n\n'.join(text_parts)
    except requests.exceptions.RequestException as e:
        raise Exception(f"Error fetching Jira ticket: {str(e)}")

def fetch_confluence_page(page_url):
    """Fetch Confluence page content using REST API"""
    auth = (ATLASSIAN_EMAIL, ATLASSIAN_API_TOKEN)
    
    # Extract page ID from URL (implementation depends on URL format)
    # This is a simplified example - actual implementation may vary
    page_id = extract_page_id_from_url(page_url)
    
    if not page_id:
        raise Exception("Could not extract page ID from URL")
    
    url = f"{ATLASSIAN_BASE_URL}/rest/api/content/{page_id}?expand=body.storage"
    
    headers = {
        'Accept': 'application/json'
    }
    
    try:
        response = requests.get(url, auth=auth, headers=headers)
        response.raise_for_status()
        data = response.json()
        
        # Extract HTML content
        html_content = data.get('body', {}).get('storage', {}).get('value', '')
        
        # Parse HTML and extract text
        soup = BeautifulSoup(html_content, 'html.parser')
        text = soup.get_text(separator='\n', strip=True)
        
        return text
    except requests.exceptions.RequestException as e:
        raise Exception(f"Error fetching Confluence page: {str(e)}")

def parse_adf_content(content):
    """Parse Atlassian Document Format (ADF) content to plain text"""
    text_parts = []
    
    if isinstance(content, list):
        for node in content:
            if node.get('type') == 'paragraph':
                para_text = extract_text_from_adf_node(node)
                if para_text:
                    text_parts.append(para_text)
            elif node.get('type') == 'heading':
                heading_text = extract_text_from_adf_node(node)
                if heading_text:
                    text_parts.append(f"\n{heading_text}\n")
            elif node.get('type') == 'bulletList' or node.get('type') == 'orderedList':
                list_items = extract_list_from_adf_node(node)
                text_parts.extend(list_items)
    
    return '\n'.join(text_parts)

def extract_text_from_adf_node(node):
    """Recursively extract text from ADF node"""
    text = []
    
    if 'content' in node:
        for child in node['content']:
            if child.get('type') == 'text':
                text.append(child.get('text', ''))
            else:
                text.append(extract_text_from_adf_node(child))
    
    return ''.join(text)

def extract_list_from_adf_node(node):
    """Extract list items from ADF list node"""
    items = []
    
    if 'content' in node:
        for item in node['content']:
            if item.get('type') == 'listItem':
                item_text = extract_text_from_adf_node(item)
                if item_text:
                    items.append(f"- {item_text}")
    
    return items

def extract_page_id_from_url(url):
    """Extract Confluence page ID from URL"""
    # This is a simplified example - actual implementation depends on URL format
    # You may need to use the Confluence REST API to search for pages by title/URL
    import re
    match = re.search(r'/pages/viewpage\.action\?pageId=(\d+)', url)
    if match:
        return match.group(1)
    return None

# Update the /extract-url endpoint
@app.route('/extract-url', methods=['POST'])
def extract_url():
    """Extract text from Jira/Confluence URL"""
    try:
        data = request.get_json()
        
        if not data or 'url' not in data:
            return jsonify({'error': 'Missing url field'}), 400
        
        url = data['url']
        
        # Parse the URL
        parsed = parse_atlassian_url(url)
        
        if not parsed:
            return jsonify({'error': 'Invalid Jira/Confluence URL'}), 400
        
        # Fetch content based on type
        if parsed['type'] == 'jira':
            text = fetch_jira_ticket(parsed['key'])
        elif parsed['type'] == 'confluence':
            text = fetch_confluence_page(parsed['url'])
        else:
            return jsonify({'error': 'Unsupported URL type'}), 400
        
        return jsonify({
            'text': text,
            'type': parsed['type'],
            'url': url
        })
    
    except Exception as e:
        logger.error(f"Error in extract-url endpoint: {e}")
        return jsonify({'error': str(e)}), 500
```

## Testing the Integration

1. Set up your `.env` file with credentials
2. Test with a Jira ticket URL:
```bash
curl -X POST http://localhost:5000/extract-url \
  -H "Content-Type: application/json" \
  -d '{"url": "https://yourcompany.atlassian.net/browse/PROJ-123"}'
```

3. Test with a Confluence page URL:
```bash
curl -X POST http://localhost:5000/extract-url \
  -H "Content-Type: application/json" \
  -d '{"url": "https://yourcompany.atlassian.net/wiki/spaces/SPACE/pages/123456"}'
```

## Security Considerations

- **Never commit `.env` files** to version control
- Use environment variables in production
- Consider implementing rate limiting for API calls
- Cache API responses to reduce load on Atlassian servers
- Handle authentication errors gracefully

## Rate Limiting

Atlassian APIs have rate limits. Consider implementing:
- Request caching
- Rate limiting middleware
- Batch processing for multiple URLs

## Additional Resources

- [Jira REST API Documentation](https://developer.atlassian.com/cloud/jira/platform/rest/v3/)
- [Confluence REST API Documentation](https://developer.atlassian.com/cloud/confluence/rest/v1/)
- [Atlassian Document Format (ADF)](https://developer.atlassian.com/cloud/jira/platform/apis/document/structure/)

