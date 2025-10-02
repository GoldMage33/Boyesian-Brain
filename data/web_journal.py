#!/usr/bin/env python3
"""
Bayesian Brain Journal - Web-based GUI using Flask

A simple web interface for creating daily journal entries.
Works on any system with Python and a web browser.
"""

try:
    from flask import Flask, render_template, request, jsonify, redirect, url_for
    FLASK_AVAILABLE = True
except ImportError:
    FLASK_AVAILABLE = False

import json
import os
from pathlib import Path
from datetime import datetime, date
import webbrowser
import threading
import time

class WebJournalApp:
    def __init__(self):
        if not FLASK_AVAILABLE:
            print("Flask not available. Installing...")
            self.install_flask()
        
        self.app = Flask(__name__)
        self.setup_routes()
        
        # Set up paths
        self.journal_root = Path(__file__).parent.parent
        self.daily_path = self.journal_root / 'daily'
        self.templates_path = self.journal_root / 'templates'
        
        # Create directories
        self.daily_path.mkdir(exist_ok=True)
        
        # Load configuration
        self.config = self.load_config()
    
    def install_flask(self):
        """Install Flask if not available."""
        import subprocess
        import sys
        
        try:
            subprocess.check_call([sys.executable, '-m', 'pip', 'install', 'flask'])
            global Flask, render_template, request, jsonify, redirect, url_for
            from flask import Flask, render_template, request, jsonify, redirect, url_for
            print("✅ Flask installed successfully!")
        except Exception as e:
            print(f"❌ Failed to install Flask: {e}")
            print("Please install Flask manually: pip install flask")
            exit(1)
    
    def load_config(self):
        """Load configuration from JSON file."""
        config_file = self.journal_root / 'data' / 'gui_config.json'
        try:
            if config_file.exists():
                with open(config_file, 'r') as f:
                    return json.load(f)
        except Exception as e:
            print(f"Error loading config: {e}")
        
        # Default config
        return {
            'tags': ['bayesian-brain', 'prediction-error', 'active-inference', 'free-energy'],
            'moods': ['Energetic', 'Focused', 'Curious', 'Contemplative', 'Frustrated'],
            'confidence_levels': ['High', 'Medium', 'Low']
        }
    
    def setup_routes(self):
        """Set up Flask routes."""
        
        @self.app.route('/')
        def index():
            today = datetime.now().strftime('%Y-%m-%d')
            entry_data = self.load_entry_data(today)
            return self.render_index_page(today, entry_data)
        
        @self.app.route('/entry/<date>')
        def entry_by_date(date):
            entry_data = self.load_entry_data(date)
            return self.render_index_page(date, entry_data)
        
        @self.app.route('/save', methods=['POST'])
        def save_entry():
            try:
                data = request.json
                date_str = data.get('date', datetime.now().strftime('%Y-%m-%d'))
                
                # Generate markdown content
                content = self.generate_markdown_content(data)
                
                # Save to file
                filename = f"{date_str}-entry.md"
                filepath = self.daily_path / filename
                
                with open(filepath, 'w', encoding='utf-8') as f:
                    f.write(content)
                
                return jsonify({'success': True, 'message': f'Entry saved to {filename}'})
                
            except Exception as e:
                return jsonify({'success': False, 'message': str(e)})
        
        @self.app.route('/load/<date>')
        def load_entry(date):
            entry_data = self.load_entry_data(date)
            return jsonify(entry_data)
    
    def render_index_page(self, date_str, entry_data):
        """Render the main page with embedded HTML."""
        html_content = f"""
<!DOCTYPE html>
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
        
        .tag-suggestions {{
            margin-top: 10px;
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
            transition: background-color 0.2s;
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
        
        .btn-secondary:hover {{
            background-color: #545b62;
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
            border: 1px solid #c3e6cb;
        }}
        
        .status.error {{
            background-color: #f8d7da;
            color: #721c24;
            border: 1px solid #f5c6cb;
        }}
        
        .metadata-row {{
            display: grid;
            grid-template-columns: 1fr 1fr 1fr;
            gap: 15px;
        }}
        
        @media (max-width: 600px) {{
            .metadata-row {{
                grid-template-columns: 1fr;
            }}
            
            .button-group {{
                flex-direction: column;
            }}
        }}
    </style>
</head>
<body>
    <div class="header">
        <h1>🧠 Bayesian Brain Journal</h1>
        <p>Daily Entry Input - Web Interface</p>
    </div>
    
    <div class="status" id="status"></div>
    
    <form id="journalForm">
        <div class="form-group">
            <label for="date">Date:</label>
            <input type="date" id="date" value="{date_str}">
        </div>
        
        <div class="form-group">
            <div class="metadata-row">
                <div>
                    <label for="mood">Mood/Energy:</label>
                    <select id="mood">
                        <option value="">Select mood...</option>
                        {"".join(f'<option value="{mood}" {"selected" if mood == entry_data.get("mood", "") else ""}>{mood}</option>' for mood in self.config["moods"])}
                    </select>
                </div>
                <div>
                    <label for="confidence">Confidence:</label>
                    <select id="confidence">
                        <option value="">Select level...</option>
                        {"".join(f'<option value="{level}" {"selected" if level == entry_data.get("confidence", "") else ""}>{level}</option>' for level in self.config["confidence_levels"])}
                    </select>
                </div>
                <div>
                    <label for="tags">Tags:</label>
                    <input type="text" id="tags" placeholder="#bayesian-brain #learning" value="{entry_data.get('tags', '')}">
                </div>
            </div>
            <div class="tag-suggestions">
                <strong>Suggested tags:</strong>
                {"".join(f'<button type="button" class="tag-btn" onclick="addTag(\'{tag}\')">#{tag}</button>' for tag in self.config["tags"])}
            </div>
        </div>
        
        <div class="form-group">
            <label for="observations">Observations & Insights:</label>
            <textarea id="observations" placeholder="Daily observations about Bayesian brain phenomena, thoughts, or experiences...">{entry_data.get('observations', '')}</textarea>
        </div>
        
        <div class="form-group">
            <label for="learning">Learning & Research:</label>
            <textarea id="learning" placeholder="New concepts learned, papers read, or research progress...">{entry_data.get('learning', '')}</textarea>
        </div>
        
        <div class="form-group">
            <label for="connections">Connections & Patterns:</label>
            <textarea id="connections" placeholder="Links between today's insights and previous entries...">{entry_data.get('connections', '')}</textarea>
        </div>
        
        <div class="form-group">
            <label for="questions">Questions & Hypotheses:</label>
            <textarea id="questions" placeholder="New questions arising or hypotheses to explore...">{entry_data.get('questions', '')}</textarea>
        </div>
        
        <div class="form-group">
            <label for="applications">Practical Applications:</label>
            <textarea id="applications" placeholder="How today's insights might apply to real-world scenarios...">{entry_data.get('applications', '')}</textarea>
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
        
        function collectFormData() {{
            return {{
                date: document.getElementById('date').value,
                mood: document.getElementById('mood').value,
                confidence: document.getElementById('confidence').value,
                tags: document.getElementById('tags').value,
                observations: document.getElementById('observations').value,
                learning: document.getElementById('learning').value,
                connections: document.getElementById('connections').value,
                questions: document.getElementById('questions').value,
                applications: document.getElementById('applications').value
            }};
        }}
        
        document.getElementById('journalForm').addEventListener('submit', async function(e) {{
            e.preventDefault();
            
            const data = collectFormData();
            
            try {{
                const response = await fetch('/save', {{
                    method: 'POST',
                    headers: {{
                        'Content-Type': 'application/json',
                    }},
                    body: JSON.stringify(data)
                }});
                
                const result = await response.json();
                
                if (result.success) {{
                    showStatus(result.message, true);
                }} else {{
                    showStatus(result.message, false);
                }}
            }} catch (error) {{
                showStatus('Error saving entry: ' + error.message, false);
            }}
        }});
        
        async function loadEntry() {{
            const date = document.getElementById('date').value;
            if (!date) {{
                showStatus('Please select a date first', false);
                return;
            }}
            
            try {{
                const response = await fetch('/load/' + date);
                const data = await response.json();
                
                // Populate form with loaded data
                document.getElementById('mood').value = data.mood || '';
                document.getElementById('confidence').value = data.confidence || '';
                document.getElementById('tags').value = data.tags || '';
                document.getElementById('observations').value = data.observations || '';
                document.getElementById('learning').value = data.learning || '';
                document.getElementById('connections').value = data.connections || '';
                document.getElementById('questions').value = data.questions || '';
                document.getElementById('applications').value = data.applications || '';
                
                if (data.observations || data.learning || data.connections || data.questions || data.applications) {{
                    showStatus('Entry loaded successfully!', true);
                }} else {{
                    showStatus('No entry found for this date', false);
                }}
            }} catch (error) {{
                showStatus('Error loading entry: ' + error.message, false);
            }}
        }}
        
        function clearForm() {{
            if (confirm('Are you sure you want to clear all fields?')) {{
                document.getElementById('journalForm').reset();
                document.getElementById('date').value = new Date().toISOString().split('T')[0];
                showStatus('Form cleared', true);
            }}
        }}
        
        function previewEntry() {{
            const data = collectFormData();
            let preview = `# Daily Entry - ${{data.date}}\\n\\n`;
            
            const sections = [
                ['Observations & Insights', data.observations],
                ['Learning & Research', data.learning],
                ['Connections & Patterns', data.connections],
                ['Questions & Hypotheses', data.questions],
                ['Practical Applications', data.applications]
            ];
            
            sections.forEach(([title, content]) => {{
                preview += `## ${{title}}\\n`;
                preview += content ? content + '\\n\\n' : '<!-- Add your content here -->\\n\\n';
            }});
            
            preview += `---\\n`;
            preview += `**Tags:** ${{data.tags}}\\n`;
            preview += `**Mood/Energy:** ${{data.mood}}\\n`;
            preview += `**Confidence Level:** ${{data.confidence}}\\n`;
            preview += `**Related Entries:** \\n`;
            
            const previewWindow = window.open('', '_blank');
            previewWindow.document.write(`
                <html>
                    <head><title>Entry Preview</title></head>
                    <body style="font-family: monospace; white-space: pre-wrap; padding: 20px;">
                        ${{preview}}
                    </body>
                </html>
            `);
        }}
        
        // Auto-save functionality
        let autoSaveTimeout;
        function autoSave() {{
            clearTimeout(autoSaveTimeout);
            autoSaveTimeout = setTimeout(() => {{
                const data = collectFormData();
                fetch('/save', {{
                    method: 'POST',
                    headers: {{ 'Content-Type': 'application/json' }},
                    body: JSON.stringify(data)
                }}).catch(() => {{}}); // Silent fail for auto-save
            }}, 30000); // 30 seconds
        }}
        
        // Add auto-save listeners
        document.querySelectorAll('input, textarea, select').forEach(element => {{
            element.addEventListener('input', autoSave);
        }});
        
        // Date change handler
        document.getElementById('date').addEventListener('change', function() {{
            const newDate = this.value;
            window.location.href = '/entry/' + newDate;
        }});
    </script>
</body>
</html>
        """
        return html_content
    
    def load_entry_data(self, date_str):
        """Load entry data from markdown file."""
        filename = f"{date_str}-entry.md"
        filepath = self.daily_path / filename
        
        if not filepath.exists():
            return {}
        
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                content = f.read()
            
            return self.parse_markdown_content(content)
        except Exception as e:
            print(f"Error loading entry: {e}")
            return {}
    
    def parse_markdown_content(self, content):
        """Parse markdown content into form data."""
        lines = content.split('\\n')
        data = {}
        current_section = None
        section_content = []
        
        for line in lines:
            if line.startswith('## Observations & Insights'):
                if current_section:
                    data[current_section] = '\\n'.join(section_content).strip()
                current_section = 'observations'
                section_content = []
            elif line.startswith('## Learning & Research'):
                if current_section:
                    data[current_section] = '\\n'.join(section_content).strip()
                current_section = 'learning'
                section_content = []
            elif line.startswith('## Connections & Patterns'):
                if current_section:
                    data[current_section] = '\\n'.join(section_content).strip()
                current_section = 'connections'
                section_content = []
            elif line.startswith('## Questions & Hypotheses'):
                if current_section:
                    data[current_section] = '\\n'.join(section_content).strip()
                current_section = 'questions'
                section_content = []
            elif line.startswith('## Practical Applications'):
                if current_section:
                    data[current_section] = '\\n'.join(section_content).strip()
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
        
        # Don't forget the last section
        if current_section:
            data[current_section] = '\\n'.join(section_content).strip()
        
        return data
    
    def generate_markdown_content(self, data):
        """Generate markdown content from form data."""
        date_str = data.get('date', datetime.now().strftime('%Y-%m-%d'))
        
        content = f"# Daily Entry - {date_str}\\n\\n"
        
        sections = [
            ("Observations & Insights", data.get('observations', '')),
            ("Learning & Research", data.get('learning', '')),
            ("Connections & Patterns", data.get('connections', '')),
            ("Questions & Hypotheses", data.get('questions', '')),
            ("Practical Applications", data.get('applications', ''))
        ]
        
        for title, section_content in sections:
            content += f"## {title}\\n"
            if section_content.strip():
                content += f"{section_content.strip()}\\n\\n"
            else:
                content += "<!-- Add your content here -->\\n\\n"
        
        content += "---\\n"
        content += f"**Tags:** {data.get('tags', '')}\\n"
        content += f"**Mood/Energy:** {data.get('mood', '')}\\n"
        content += f"**Confidence Level:** {data.get('confidence', '')}\\n"
        content += "**Related Entries:** \\n"
        
        return content
    
    def run(self):
        """Start the web application."""
        def open_browser():
            time.sleep(1.5)  # Give the server time to start
            webbrowser.open('http://localhost:5000')
        
        # Open browser in a separate thread
        threading.Thread(target=open_browser, daemon=True).start()
        
        print("🧠 Starting Bayesian Brain Journal Web Interface...")
        print("📱 Opening browser at http://localhost:5000")
        print("🛑 Press Ctrl+C to stop the server")
        
        try:
            self.app.run(host='localhost', port=5000, debug=False)
        except KeyboardInterrupt:
            print("\\n👋 Journal web interface stopped. Happy journaling!")

def main():
    """Main function to run the web app."""
    app = WebJournalApp()
    app.run()

if __name__ == "__main__":
    main()
