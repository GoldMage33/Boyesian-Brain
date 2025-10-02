#!/usr/bin/env python3
"""
Bayesian Brain Journal - Simple Web Interface

A lightweight web-based GUI using Python's built-in http.server.
No external dependencies required beyond Python standard library.
"""

import http.server
import socketserver
import webbrowser
import threading
import time
import json
import os
from pathlib import Path
from datetime import datetime
import urllib.parse
import cgi

class JournalHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        # Set up paths
        self.journal_root = Path(__file__).parent.parent
        self.daily_path = self.journal_root / 'daily'
        self.daily_path.mkdir(exist_ok=True)
        
        # Load config
        self.config = self.load_config()
        
        super().__init__(*args, **kwargs)
    
    def load_config(self):
        """Load configuration."""
        config_file = self.journal_root / 'data' / 'gui_config.json'
        try:
            if config_file.exists():
                with open(config_file, 'r') as f:
                    return json.load(f)
        except:
            pass
        
        return {
            'tags': ['bayesian-brain', 'prediction-error', 'active-inference', 'free-energy'],
            'moods': ['Energetic', 'Focused', 'Curious', 'Contemplative'],
            'confidence_levels': ['High', 'Medium', 'Low']
        }
    
    def do_GET(self):
        """Handle GET requests."""
        if self.path == '/' or self.path.startswith('/?'):
            self.serve_main_page()
        elif self.path.startswith('/load/'):
            date_str = self.path.split('/load/')[1]
            self.serve_entry_data(date_str)
        else:
            super().do_GET()
    
    def do_POST(self):
        """Handle POST requests."""
        if self.path == '/save':
            self.handle_save_entry()
        else:
            self.send_error(404)
    
    def serve_main_page(self):
        """Serve the main journal interface."""
        # Parse query parameters for date
        query_params = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
        date_str = query_params.get('date', [datetime.now().strftime('%Y-%m-%d')])[0]
        
        # Load entry data if exists
        entry_data = self.load_entry_data(date_str)
        
        html_content = self.generate_html_page(date_str, entry_data)
        
        self.send_response(200)
        self.send_header('Content-type', 'text/html')
        self.end_headers()
        self.wfile.write(html_content.encode('utf-8'))
    
    def serve_entry_data(self, date_str):
        """Serve entry data as JSON."""
        entry_data = self.load_entry_data(date_str)
        
        self.send_response(200)
        self.send_header('Content-type', 'application/json')
        self.end_headers()
        self.wfile.write(json.dumps(entry_data).encode('utf-8'))
    
    def handle_save_entry(self):
        """Handle saving an entry."""
        try:
            content_length = int(self.headers['Content-Length'])
            post_data = self.rfile.read(content_length)
            
            # Parse form data
            form_data = urllib.parse.parse_qs(post_data.decode('utf-8'))
            
            # Extract data
            data = {}
            for key, value_list in form_data.items():
                data[key] = value_list[0] if value_list else ''
            
            # Generate markdown
            markdown_content = self.generate_markdown_content(data)
            
            # Save to file
            date_str = data.get('date', datetime.now().strftime('%Y-%m-%d'))
            filename = f"{date_str}-entry.md"
            filepath = self.daily_path / filename
            
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(markdown_content)
            
            # Send success response
            response = {'success': True, 'message': f'Entry saved to {filename}'}
            
        except Exception as e:
            response = {'success': False, 'message': str(e)}
        
        self.send_response(200)
        self.send_header('Content-type', 'application/json')
        self.end_headers()
        self.wfile.write(json.dumps(response).encode('utf-8'))
    
    def load_entry_data(self, date_str):
        """Load entry data from file."""
        filename = f"{date_str}-entry.md"
        filepath = self.daily_path / filename
        
        if not filepath.exists():
            return {}
        
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                content = f.read()
            return self.parse_markdown_content(content)
        except:
            return {}
    
    def parse_markdown_content(self, content):
        """Parse markdown content."""
        lines = content.split('\n')
        data = {}
        current_section = None
        section_content = []
        
        for line in lines:
            if line.startswith('## Observations & Insights'):
                if current_section:
                    data[current_section] = '\n'.join(section_content).strip()
                current_section = 'observations'
                section_content = []
            elif line.startswith('## Learning & Research'):
                if current_section:
                    data[current_section] = '\n'.join(section_content).strip()
                current_section = 'learning'
                section_content = []
            elif line.startswith('## Connections & Patterns'):
                if current_section:
                    data[current_section] = '\n'.join(section_content).strip()
                current_section = 'connections'
                section_content = []
            elif line.startswith('## Questions & Hypotheses'):
                if current_section:
                    data[current_section] = '\n'.join(section_content).strip()
                current_section = 'questions'
                section_content = []
            elif line.startswith('## Practical Applications'):
                if current_section:
                    data[current_section] = '\n'.join(section_content).strip()
                current_section = 'applications'
                section_content = []
            elif line.startswith('**Tags:**'):
                data['tags'] = line.replace('**Tags:**', '').strip()
            elif line.startswith('**Mood/Energy:**'):
                data['mood'] = line.replace('**Mood/Energy:**', '').strip()
            elif line.startswith('**Confidence Level:**'):
                data['confidence'] = line.replace('**Confidence Level:**', '').strip()
            elif current_section and not line.startswith('#') and not line.startswith('**') and not line.startswith('---'):
                if line.strip() and not line.startswith('<!--'):
                    section_content.append(line)
        
        if current_section:
            data[current_section] = '\n'.join(section_content).strip()
        
        return data
    
    def generate_markdown_content(self, data):
        """Generate markdown from form data."""
        date_str = data.get('date', datetime.now().strftime('%Y-%m-%d'))
        
        content = f"# Daily Entry - {date_str}\n\n"
        
        sections = [
            ("Observations & Insights", data.get('observations', '')),
            ("Learning & Research", data.get('learning', '')),
            ("Connections & Patterns", data.get('connections', '')),
            ("Questions & Hypotheses", data.get('questions', '')),
            ("Practical Applications", data.get('applications', ''))
        ]
        
        for title, section_content in sections:
            content += f"## {title}\n"
            if section_content.strip():
                content += f"{section_content.strip()}\n\n"
            else:
                content += "<!-- Add your content here -->\n\n"
        
        content += "---\n"
        content += f"**Tags:** {data.get('tags', '')}\n"
        content += f"**Mood/Energy:** {data.get('mood', '')}\n"
        content += f"**Confidence Level:** {data.get('confidence', '')}\n"
        content += "**Related Entries:** \n"
        
        return content
    
    def generate_html_page(self, date_str, entry_data):
        """Generate the HTML page."""
        mood_options = ""
        for mood in self.config['moods']:
            selected = 'selected' if mood == entry_data.get('mood', '') else ''
            mood_options += f'<option value="{mood}" {selected}>{mood}</option>'
        
        confidence_options = ""
        for level in self.config['confidence_levels']:
            selected = 'selected' if level == entry_data.get('confidence', '') else ''
            confidence_options += f'<option value="{level}" {selected}>{level}</option>'
        
        tag_buttons = ""
        for tag in self.config['tags']:
            tag_buttons += f'<button type="button" class="tag-btn" onclick="addTag(\'{tag}\')">#{tag}</button> '
        
        return f'''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>🧠 Bayesian Brain Journal</title>
    <style>
        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            max-width: 800px;
            margin: 0 auto;
            padding: 20px;
            background-color: #f8f9fa;
            line-height: 1.6;
        }}
        .header {{
            text-align: center;
            margin-bottom: 30px;
            padding: 20px;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            border-radius: 10px;
        }}
        .form-group {{
            margin-bottom: 20px;
            background: white;
            padding: 15px;
            border-radius: 8px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }}
        .form-group label {{
            display: block;
            margin-bottom: 8px;
            font-weight: 600;
            color: #2c3e50;
        }}
        .form-group input, .form-group select, .form-group textarea {{
            width: 100%;
            padding: 10px;
            border: 2px solid #e9ecef;
            border-radius: 5px;
            font-size: 14px;
            box-sizing: border-box;
        }}
        .form-group textarea {{
            min-height: 100px;
            resize: vertical;
            font-family: inherit;
        }}
        .metadata-row {{
            display: grid;
            grid-template-columns: 1fr 1fr 1fr;
            gap: 15px;
        }}
        .tag-btn {{
            display: inline-block;
            padding: 4px 8px;
            margin: 2px;
            background-color: #e9ecef;
            border: none;
            border-radius: 15px;
            cursor: pointer;
            font-size: 12px;
        }}
        .tag-btn:hover {{
            background-color: #6c757d;
            color: white;
        }}
        .button-group {{
            display: flex;
            gap: 10px;
            justify-content: center;
            margin-top: 30px;
        }}
        .btn {{
            padding: 12px 24px;
            border: none;
            border-radius: 6px;
            cursor: pointer;
            font-size: 16px;
            font-weight: 600;
            transition: all 0.2s;
        }}
        .btn-primary {{
            background-color: #007bff;
            color: white;
        }}
        .btn-primary:hover {{
            background-color: #0056b3;
        }}
        .btn-secondary {{
            background-color: #6c757d;
            color: white;
        }}
        .status {{
            position: fixed;
            top: 20px;
            right: 20px;
            padding: 10px 20px;
            border-radius: 5px;
            font-weight: 600;
            z-index: 1000;
            display: none;
        }}
        .status.success {{
            background-color: #d4edda;
            color: #155724;
        }}
        .status.error {{
            background-color: #f8d7da;
            color: #721c24;
        }}
    </style>
</head>
<body>
    <div class="header">
        <h1>🧠 Bayesian Brain Journal</h1>
        <p>Daily Entry Input - Simple Web Interface</p>
    </div>
    
    <div class="status" id="status"></div>
    
    <form id="journalForm">
        <div class="form-group">
            <label for="date">Date:</label>
            <input type="date" id="date" name="date" value="{date_str}">
        </div>
        
        <div class="form-group">
            <div class="metadata-row">
                <div>
                    <label for="mood">Mood/Energy:</label>
                    <select id="mood" name="mood">
                        <option value="">Select mood...</option>
                        {mood_options}
                    </select>
                </div>
                <div>
                    <label for="confidence">Confidence:</label>
                    <select id="confidence" name="confidence">
                        <option value="">Select level...</option>
                        {confidence_options}
                    </select>
                </div>
                <div>
                    <label for="tags">Tags:</label>
                    <input type="text" id="tags" name="tags" placeholder="#bayesian-brain #learning" value="{entry_data.get('tags', '')}">
                </div>
            </div>
            <div style="margin-top: 10px;">
                <strong>Suggested tags:</strong><br>
                {tag_buttons}
            </div>
        </div>
        
        <div class="form-group">
            <label for="observations">Observations & Insights:</label>
            <textarea id="observations" name="observations" placeholder="Daily observations about Bayesian brain phenomena...">{entry_data.get('observations', '')}</textarea>
        </div>
        
        <div class="form-group">
            <label for="learning">Learning & Research:</label>
            <textarea id="learning" name="learning" placeholder="New concepts learned, papers read, or research progress...">{entry_data.get('learning', '')}</textarea>
        </div>
        
        <div class="form-group">
            <label for="connections">Connections & Patterns:</label>
            <textarea id="connections" name="connections" placeholder="Links between today's insights and previous entries...">{entry_data.get('connections', '')}</textarea>
        </div>
        
        <div class="form-group">
            <label for="questions">Questions & Hypotheses:</label>
            <textarea id="questions" name="questions" placeholder="New questions arising or hypotheses to explore...">{entry_data.get('questions', '')}</textarea>
        </div>
        
        <div class="form-group">
            <label for="applications">Practical Applications:</label>
            <textarea id="applications" name="applications" placeholder="How today's insights might apply to real-world scenarios...">{entry_data.get('applications', '')}</textarea>
        </div>
        
        <div class="button-group">
            <button type="submit" class="btn btn-primary">💾 Save Entry</button>
            <button type="button" class="btn btn-secondary" onclick="loadEntry()">📂 Load Entry</button>
            <button type="button" class="btn btn-secondary" onclick="clearForm()">🗑️ Clear All</button>
            <button type="button" class="btn btn-secondary" onclick="previewEntry()">👁️ Preview</button>
        </div>
    </form>
    
    <script>
        function addTag(tag) {{
            const tagsInput = document.getElementById('tags');
            const currentTags = tagsInput.value;
            const tagToAdd = '#' + tag;
            
            if (!currentTags.includes(tagToAdd)) {{
                if (currentTags) {{
                    tagsInput.value = currentTags + ', ' + tagToAdd;
                }} else {{
                    tagsInput.value = tagToAdd;
                }}
            }}
        }}
        
        function showStatus(message, isSuccess = true) {{
            const status = document.getElementById('status');
            status.textContent = message;
            status.className = 'status ' + (isSuccess ? 'success' : 'error');
            status.style.display = 'block';
            
            setTimeout(() => {{
                status.style.display = 'none';
            }}, 3000);
        }}
        
        document.getElementById('journalForm').addEventListener('submit', function(e) {{
            e.preventDefault();
            
            const formData = new FormData(this);
            const params = new URLSearchParams(formData);
            
            fetch('/save', {{
                method: 'POST',
                headers: {{
                    'Content-Type': 'application/x-www-form-urlencoded',
                }},
                body: params
            }})
            .then(response => response.json())
            .then(result => {{
                if (result.success) {{
                    showStatus(result.message, true);
                }} else {{
                    showStatus(result.message, false);
                }}
            }})
            .catch(error => {{
                showStatus('Error saving entry: ' + error.message, false);
            }});
        }});
        
        function loadEntry() {{
            const date = document.getElementById('date').value;
            if (!date) {{
                showStatus('Please select a date first', false);
                return;
            }}
            
            window.location.href = '/?date=' + date;
        }}
        
        function clearForm() {{
            if (confirm('Are you sure you want to clear all fields?')) {{
                document.getElementById('journalForm').reset();
                document.getElementById('date').value = new Date().toISOString().split('T')[0];
            }}
        }}
        
        function previewEntry() {{
            const form = document.getElementById('journalForm');
            const formData = new FormData(form);
            
            let preview = 'Daily Entry - ' + formData.get('date') + '\\n\\n';
            
            const sections = [
                ['Observations & Insights', formData.get('observations')],
                ['Learning & Research', formData.get('learning')],
                ['Connections & Patterns', formData.get('connections')],
                ['Questions & Hypotheses', formData.get('questions')],
                ['Practical Applications', formData.get('applications')]
            ];
            
            sections.forEach(([title, content]) => {{
                preview += title + '\\n';
                preview += (content || '<!-- Add your content here -->') + '\\n\\n';
            }});
            
            preview += '---\\n';
            preview += 'Tags: ' + (formData.get('tags') || '') + '\\n';
            preview += 'Mood/Energy: ' + (formData.get('mood') || '') + '\\n';
            preview += 'Confidence Level: ' + (formData.get('confidence') || '') + '\\n';
            
            const previewWindow = window.open('', '_blank');
            previewWindow.document.write('<pre style="font-family: monospace; white-space: pre-wrap; padding: 20px;">' + preview + '</pre>');
        }}
        
        // Date change handler
        document.getElementById('date').addEventListener('change', function() {{
            const newDate = this.value;
            window.location.href = '/?date=' + newDate;
        }});
    </script>
</body>
</html>'''

def main():
    """Run the simple web server."""
    PORT = 8080
    
    print("🧠 Starting Bayesian Brain Journal Web Interface...")
    print(f"📱 Opening browser at http://localhost:{PORT}")
    print("🛑 Press Ctrl+C to stop the server")
    
    def open_browser():
        time.sleep(1.5)
        webbrowser.open(f'http://localhost:{PORT}')
    
    # Open browser in separate thread
    browser_thread = threading.Thread(target=open_browser)
    browser_thread.daemon = True
    browser_thread.start()
    
    # Start server
    try:
        with socketserver.TCPServer(("", PORT), JournalHandler) as httpd:
            httpd.serve_forever()
    except KeyboardInterrupt:
        print("\n👋 Journal web interface stopped. Happy journaling!")

if __name__ == "__main__":
    main()
