#!/usr/bin/env python3
"""
Integrated Bayesian Brain Journal with Real-time Analysis

Combines the web-based journal interface with real-time Bayesian inference
to analyze your thinking patterns as you write.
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
import queue
import numpy as np

# Import our Bayesian Brain
try:
    from realtime_bayesian_brain import BayesianBrain
    BAYESIAN_BRAIN_AVAILABLE = True
except ImportError:
    BAYESIAN_BRAIN_AVAILABLE = False
    print("⚠️  Bayesian Brain not available - running in basic mode")


class IntegratedJournalHandler(http.server.SimpleHTTPRequestHandler):
    """Enhanced journal handler with real-time Bayesian analysis."""
    
    def __init__(self, *args, **kwargs):
        # Set up paths
        self.journal_root = Path(__file__).parent.parent
        self.daily_path = self.journal_root / 'daily'
        self.daily_path.mkdir(exist_ok=True)
        
        # Load config
        self.config = self.load_config()
        
        # Initialize Bayesian Brain for real-time analysis
        if BAYESIAN_BRAIN_AVAILABLE:
            self.brain = BayesianBrain(
                initial_prior=0.5,
                learning_rate=0.1,
                memory_length=100
            )
            self.brain.start_realtime_processing()
            self.analysis_enabled = True
        else:
            self.brain = None
            self.analysis_enabled = False
        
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
            'tags': ['bayesian-brain', 'prediction-error', 'active-inference', 'free-energy', 'mood-tracking', 'endogenous-factors'],
            'moods': ['Happy', 'Excited', 'Optimistic', 'Confident', 'Peaceful', 'Energetic', 'Focused', 'Curious', 'Contemplative', 'Calm', 'Okay', 'Tired', 'Confused', 'Worried', 'Anxious', 'Frustrated', 'Sad', 'Overwhelmed'],
            'confidence_levels': ['High', 'Medium', 'Low'],
            'energy_levels': list(range(1, 11)),
            'phrase_patterns': ['certainty', 'uncertainty', 'temporal', 'cognitive', 'planning', 'reflection']
        }
    
    def do_GET(self):
        """Handle GET requests."""
        if self.path == '/' or self.path.startswith('/?'):
            self.serve_main_page()
        elif self.path.startswith('/load/'):
            date_str = self.path.split('/load/')[1]
            self.serve_entry_data(date_str)
        elif self.path == '/brain_status':
            self.serve_brain_status()
        else:
            super().do_GET()
    
    def do_POST(self):
        """Handle POST requests."""
        if self.path == '/save':
            self.handle_save_entry()
        elif self.path == '/analyze_text':
            self.handle_text_analysis()
        else:
            self.send_error(404)
    
    def serve_main_page(self):
        """Serve the enhanced main page with real-time analysis."""
        # Parse query parameters for date
        query_params = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
        date_str = query_params.get('date', [datetime.now().strftime('%Y-%m-%d')])[0]
        
        # Load entry data if exists
        entry_data = self.load_entry_data(date_str)
        
        html_content = self.generate_enhanced_html_page(date_str, entry_data)
        
        self.send_response(200)
        self.send_header('Content-type', 'text/html')
        self.end_headers()
        self.wfile.write(html_content.encode('utf-8'))
    
    def serve_brain_status(self):
        """Serve current brain analysis status."""
        if self.analysis_enabled and self.brain:
            status = self.brain.get_state_summary()
        else:
            status = {'analysis_enabled': False, 'message': 'Bayesian analysis not available'}
        
        self.send_response(200)
        self.send_header('Content-type', 'application/json')
        self.end_headers()
        self.wfile.write(json.dumps(status).encode('utf-8'))
    
    def handle_text_analysis(self):
        """Handle real-time text analysis requests."""
        try:
            content_length = int(self.headers['Content-Length'])
            post_data = self.rfile.read(content_length)
            
            # Parse the text data
            data = json.loads(post_data.decode('utf-8'))
            text = data.get('text', '')
            
            # Analyze the text with Bayesian Brain
            analysis_result = self.analyze_text_with_brain(text)
            
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.end_headers()
            self.wfile.write(json.dumps(analysis_result).encode('utf-8'))
            
        except Exception as e:
            error_response = {'error': str(e), 'analysis_enabled': False}
            self.send_response(500)
            self.send_header('Content-type', 'application/json')
            self.end_headers()
            self.wfile.write(json.dumps(error_response).encode('utf-8'))
    
    def analyze_text_with_brain(self, text):
        """Enhanced text analysis using comprehensive Bayesian Brain analysis."""
        if not self.analysis_enabled or not self.brain:
            return {'analysis_enabled': False}
        
        # Use comprehensive analysis from enhanced Bayesian Brain
        analysis = self.brain.analyze_text_comprehensive(text)
        
        # Calculate evidence based on comprehensive analysis
        if len(text.split()) > 0:
            # Base evidence from mood score
            mood_score = analysis['mood_score']
            base_evidence = 0.5 + (mood_score * 0.3)  # Scale mood to influence evidence
            
            # Adjust based on phrase patterns
            pattern_adjustment = 0.0
            phrases = analysis['phrases']
            
            if 'certainty' in phrases:
                pattern_adjustment += 0.15
            if 'uncertainty' in phrases:
                pattern_adjustment -= 0.15
            if 'planning' in phrases:
                pattern_adjustment += 0.1
            if 'reflection' in phrases:
                pattern_adjustment += 0.1
            if 'cognitive' in phrases:
                pattern_adjustment += 0.05
            
            # Adjust based on endogenous factors
            endogenous = analysis['endogenous']
            
            # Time of day influence
            hour = endogenous['time_of_day']
            if 9 <= hour <= 11 or 14 <= hour <= 16:  # Peak cognitive hours
                pattern_adjustment += 0.05
            elif hour < 6 or hour > 22:  # Late/early hours
                pattern_adjustment -= 0.1
            
            # Energy and physical state
            if endogenous.get('energy_level', 0) > 0:
                pattern_adjustment += 0.1
            if endogenous.get('physical_state', 0) > 0:
                pattern_adjustment += 0.05
            
            # Text complexity factors
            complexity_ratio = endogenous.get('capitalization_ratio', 0)
            if complexity_ratio > 0.1:  # High caps might indicate strong emotion
                pattern_adjustment += 0.05
            
            questions = endogenous.get('question_marks', 0)
            if questions > 2:  # Many questions = uncertainty
                pattern_adjustment -= 0.1
            
            # Semantic clustering influence
            semantic_patterns = analysis['patterns']
            if semantic_patterns:
                # More diverse topics might indicate deeper thinking
                topic_diversity = len(semantic_patterns)
                pattern_adjustment += min(0.1, topic_diversity * 0.02)
            
            # Final evidence calculation
            evidence = base_evidence + pattern_adjustment
            evidence = max(0.1, min(0.9, evidence))  # Clamp to reasonable range
            
            # Calculate basic text metrics for display
            word_count = len(text.split())
            char_count = len(text)
            complexity = char_count / max(word_count, 1)
            engagement_chars = text.count('?') + text.count('!') + text.count(':')
            engagement = min(1.0, engagement_chars / max(1, word_count / 10))
            
            # Add evidence to brain
            self.brain.add_evidence(evidence, context={
                'text_length': len(text),
                'analysis_data': analysis,
                'comprehensive_analysis': True
            })
            
            # Get current brain state
            brain_state = self.brain.get_state_summary()
            
            return {
                'analysis_enabled': True,
                'evidence_value': evidence,
                'current_belief': brain_state['current_belief'],
                'prediction': brain_state['prediction'],
                'total_updates': brain_state['total_updates'],
                'comprehensive_analysis': {
                    'mood_score': analysis['mood_score'],
                    'phrases_detected': analysis['phrases'],
                    'endogenous_factors': analysis['endogenous'],
                    'semantic_patterns': analysis['patterns']
                },
                'text_metrics': {
                    'word_count': word_count,
                    'complexity': complexity,
                    'engagement': engagement,
                    'mood_influence': mood_score
                }
            }
        else:
            return {'analysis_enabled': True, 'evidence_value': 0.5, 'message': 'No text to analyze'}
    
    def handle_save_entry(self):
        """Handle saving an entry with Bayesian analysis."""
        try:
            content_length = int(self.headers['Content-Length'])
            post_data = self.rfile.read(content_length)
            
            # Parse form data
            form_data = urllib.parse.parse_qs(post_data.decode('utf-8'))
            
            # Extract data
            data = {}
            for key, value_list in form_data.items():
                data[key] = value_list[0] if value_list else ''
            
            # Analyze the complete entry
            full_text = ' '.join([
                data.get('observations', ''),
                data.get('learning', ''),
                data.get('connections', ''),
                data.get('questions', ''),
                data.get('applications', '')
            ])
            
            analysis_result = self.analyze_text_with_brain(full_text)
            
            # Generate markdown with analysis
            markdown_content = self.generate_markdown_with_analysis(data, analysis_result)
            
            # Save to file
            date_str = data.get('date', datetime.now().strftime('%Y-%m-%d'))
            filename = f"{date_str}-entry.md"
            filepath = self.daily_path / filename
            
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(markdown_content)
            
            # Send success response with analysis
            response = {
                'success': True, 
                'message': f'Entry saved to {filename}',
                'analysis': analysis_result
            }
            
        except Exception as e:
            response = {'success': False, 'message': str(e)}
        
        self.send_response(200)
        self.send_header('Content-type', 'application/json')
        self.end_headers()
        self.wfile.write(json.dumps(response).encode('utf-8'))
    
    def generate_markdown_with_analysis(self, data, analysis_result):
        """Generate markdown content with Bayesian analysis."""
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
        
        # Add Bayesian analysis section if available
        if analysis_result.get('analysis_enabled'):
            content += "## Real-time Bayesian Analysis\n"
            content += f"**Evidence Value**: {analysis_result.get('evidence_value', 0):.3f}\n"
            content += f"**Current Belief**: {analysis_result.get('current_belief', 0.5):.3f}\n"
            
            prediction = analysis_result.get('prediction', {})
            content += f"**Prediction**: {prediction.get('prediction', 0.5):.3f} ({prediction.get('trend', 'unknown')})\n"
            content += f"**Total Updates**: {analysis_result.get('total_updates', 0)}\n"
            
            metrics = analysis_result.get('text_metrics', {})
            if metrics:
                content += f"**Text Complexity**: {metrics.get('complexity', 0):.2f}\n"
                content += f"**Engagement Score**: {metrics.get('engagement', 0):.2f}\n"
                content += f"**Bayesian Relevance**: {metrics.get('bayesian_score', 0):.2f}\n"
            content += "\n"
        
        content += "---\n"
        content += "## Metadata\n"
        content += f"**Mood:** {data.get('mood', '')}\n"
        content += f"**Energy Level:** {data.get('energy_level', '')}/10\n"
        content += f"**Sleep Quality:** {data.get('sleep_quality', '')}/10\n"
        content += f"**Physical Comfort:** {data.get('physical_comfort', '')}\n"
        content += f"**Social Context:** {data.get('social_context', '')}\n"
        content += f"**Location:** {data.get('location', '')}\n"
        content += f"**Recent Activities:** {data.get('recent_activities', '')}\n"
        content += f"**Confidence Level:** {data.get('confidence', '')}\n"
        content += f"**Tags:** {data.get('tags', '')}\n"
        content += "**Related Entries:** \n"
        
        return content
    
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
            elif line.startswith('**Mood:**'):
                data['mood'] = line.replace('**Mood:**', '').strip()
            elif line.startswith('**Energy Level:**'):
                data['energy_level'] = line.replace('**Energy Level:**', '').replace('/10', '').strip()
            elif line.startswith('**Sleep Quality:**'):
                data['sleep_quality'] = line.replace('**Sleep Quality:**', '').replace('/10', '').strip()
            elif line.startswith('**Physical Comfort:**'):
                data['physical_comfort'] = line.replace('**Physical Comfort:**', '').strip()
            elif line.startswith('**Social Context:**'):
                data['social_context'] = line.replace('**Social Context:**', '').strip()
            elif line.startswith('**Location:**'):
                data['location'] = line.replace('**Location:**', '').strip()
            elif line.startswith('**Recent Activities:**'):
                data['recent_activities'] = line.replace('**Recent Activities:**', '').strip()
            elif line.startswith('**Confidence Level:**'):
                data['confidence'] = line.replace('**Confidence Level:**', '').strip()
            elif current_section and not line.startswith('#') and not line.startswith('**') and not line.startswith('---'):
                if line.strip() and not line.startswith('<!--'):
                    section_content.append(line)
        
        if current_section:
            data[current_section] = '\n'.join(section_content).strip()
        
        return data
    
    def generate_enhanced_html_page(self, date_str, entry_data):
        """Generate HTML page with real-time Bayesian analysis."""
        # Generate options for dropdowns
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
        
        analysis_panel = ""
        if self.analysis_enabled:
            analysis_panel = '''
            <div class="form-group">
                <div class="analysis-panel">
                    <h3>🧠 Real-time Bayesian Analysis</h3>
                    <div id="analysis-results">
                        <p>Start typing to see real-time cognitive analysis...</p>
                    </div>
                    <div class="analysis-metrics">
                        <div class="metric">
                            <label>Current Belief:</label>
                            <span id="current-belief">0.500</span>
                        </div>
                        <div class="metric">
                            <label>Evidence Value:</label>
                            <span id="evidence-value">0.500</span>
                        </div>
                        <div class="metric">
                            <label>Prediction:</label>
                            <span id="prediction">0.500</span>
                        </div>
                    </div>
                </div>
            </div>
            '''
        
        return f'''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>🧠 Bayesian Brain Journal - Enhanced</title>
    <style>
        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            max-width: 900px;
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
        .analysis-panel {{
            background: linear-gradient(135deg, #f8f9fa 0%, #e9ecef 100%);
            border: 2px solid #dee2e6;
            border-radius: 10px;
            padding: 15px;
            margin-top: 10px;
        }}
        .analysis-panel h3 {{
            margin-top: 0;
            color: #495057;
        }}
        .analysis-metrics {{
            display: grid;
            grid-template-columns: 1fr 1fr 1fr;
            gap: 15px;
            margin-top: 15px;
        }}
        .metric {{
            text-align: center;
            padding: 10px;
            background: white;
            border-radius: 5px;
            border: 1px solid #dee2e6;
        }}
        .metric label {{
            display: block;
            font-size: 12px;
            color: #6c757d;
            margin-bottom: 5px;
        }}
        .metric span {{
            font-size: 18px;
            font-weight: bold;
            color: #007bff;
        }}
    </style>
</head>
<body>
    <div class="header">
        <h1>🧠 Bayesian Brain Journal</h1>
        <p>Enhanced with Real-time Cognitive Analysis</p>
        {"<p>✅ Bayesian Analysis Active</p>" if self.analysis_enabled else "<p>⚠️ Basic Mode (No Analysis)</p>"}
    </div>
    
    <div class="status" id="status"></div>
    
    <form id="journalForm">
        <div class="form-group">
            <label for="date">Date:</label>
            <input type="date" id="date" name="date" value="{date_str}">
        </div>
        
        <!-- Enhanced Mood & State Assessment -->
        <div class="form-group">
            <label><strong>Cognitive & Emotional State</strong></label>
            <div class="metadata-row">
                <div>
                    <label for="mood">Current Mood:</label>
                    <select id="mood" name="mood">
                        <option value="">Select mood...</option>
                        {mood_options}
                    </select>
                </div>
                <div>
                    <label for="energy_level">Energy Level (1-10):</label>
                    <input type="range" id="energy_level" name="energy_level" min="1" max="10" value="{entry_data.get('energy_level', '5')}" 
                           oninput="this.nextElementSibling.value = this.value">
                    <output>{entry_data.get('energy_level', '5')}</output>
                </div>
                <div>
                    <label for="confidence">Confidence:</label>
                    <select id="confidence" name="confidence">
                        <option value="">Select level...</option>
                        {confidence_options}
                    </select>
                </div>
            </div>
        </div>
        
        <!-- Endogenous Factors -->
        <div class="form-group">
            <label><strong>Endogenous Circumstances</strong></label>
            <div class="metadata-row">
                <div>
                    <label for="sleep_quality">Sleep Quality (1-10):</label>
                    <input type="range" id="sleep_quality" name="sleep_quality" min="1" max="10" value="{entry_data.get('sleep_quality', '5')}"
                           oninput="this.nextElementSibling.value = this.value">
                    <output>{entry_data.get('sleep_quality', '5')}</output>
                </div>
                <div>
                    <label for="physical_comfort">Physical Comfort:</label>
                    <select id="physical_comfort" name="physical_comfort">
                        <option value="">Select...</option>
                        <option value="Very comfortable">Very comfortable</option>
                        <option value="Comfortable">Comfortable</option>
                        <option value="Neutral">Neutral</option>
                        <option value="Uncomfortable">Uncomfortable</option>
                        <option value="Very uncomfortable">Very uncomfortable</option>
                    </select>
                </div>
                <div>
                    <label for="social_context">Social Context:</label>
                    <select id="social_context" name="social_context">
                        <option value="">Select...</option>
                        <option value="Alone - focused">Alone - focused</option>
                        <option value="Alone - isolated">Alone - isolated</option>
                        <option value="With others - energized">With others - energized</option>
                        <option value="With others - drained">With others - drained</option>
                        <option value="After social interaction">After social interaction</option>
                    </select>
                </div>
            </div>
        </div>
        
        <div class="form-group">
            <div class="metadata-row">
                <div>
                    <label for="tags">Tags:</label>
                    <input type="text" id="tags" name="tags" placeholder="#bayesian-brain #learning #mood-tracking" value="{entry_data.get('tags', '')}">
                </div>
                <div>
                    <label for="location">Location/Environment:</label>
                    <input type="text" id="location" name="location" placeholder="Home office, coffee shop, etc." value="{entry_data.get('location', '')}">
                </div>
                <div>
                    <label for="recent_activities">Recent Activities:</label>
                    <input type="text" id="recent_activities" name="recent_activities" placeholder="What did you do in the last 2 hours?" value="{entry_data.get('recent_activities', '')}">
                </div>
            </div>
            <div style="margin-top: 10px;">
                <strong>Suggested tags:</strong><br>
                {tag_buttons}
            </div>
        </div>
        
        {analysis_panel}
        
        <div class="form-group">
            <label for="observations">Observations & Insights:</label>
            <textarea id="observations" name="observations" placeholder="Daily observations about Bayesian brain phenomena..." oninput="analyzeText()">{entry_data.get('observations', '')}</textarea>
        </div>
        
        <div class="form-group">
            <label for="learning">Learning & Research:</label>
            <textarea id="learning" name="learning" placeholder="New concepts learned, papers read, or research progress..." oninput="analyzeText()">{entry_data.get('learning', '')}</textarea>
        </div>
        
        <div class="form-group">
            <label for="connections">Connections & Patterns:</label>
            <textarea id="connections" name="connections" placeholder="Links between today's insights and previous entries..." oninput="analyzeText()">{entry_data.get('connections', '')}</textarea>
        </div>
        
        <div class="form-group">
            <label for="questions">Questions & Hypotheses:</label>
            <textarea id="questions" name="questions" placeholder="New questions arising or hypotheses to explore..." oninput="analyzeText()">{entry_data.get('questions', '')}</textarea>
        </div>
        
        <div class="form-group">
            <label for="applications">Practical Applications:</label>
            <textarea id="applications" name="applications" placeholder="How today's insights might apply to real-world scenarios..." oninput="analyzeText()">{entry_data.get('applications', '')}</textarea>
        </div>
        
        <div class="button-group">
            <button type="submit" class="btn btn-primary">💾 Save Entry</button>
            <button type="button" class="btn btn-secondary" onclick="loadEntry()">📂 Load Entry</button>
            <button type="button" class="btn btn-secondary" onclick="clearForm()">🗑️ Clear All</button>
            <button type="button" class="btn btn-secondary" onclick="previewEntry()">👁️ Preview</button>
        </div>
    </form>
    
    <script>
        let analysisTimeout;
        const analysisEnabled = {str(self.analysis_enabled).lower()};
        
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
        
        function analyzeText() {{
            if (!analysisEnabled) return;
            
            // Debounce the analysis
            clearTimeout(analysisTimeout);
            analysisTimeout = setTimeout(() => {{
                const allText = [
                    document.getElementById('observations').value,
                    document.getElementById('learning').value,
                    document.getElementById('connections').value,
                    document.getElementById('questions').value,
                    document.getElementById('applications').value
                ].join(' ');
                
                if (allText.trim().length > 10) {{
                    fetch('/analyze_text', {{
                        method: 'POST',
                        headers: {{
                            'Content-Type': 'application/json',
                        }},
                        body: JSON.stringify({{ text: allText }})
                    }})
                    .then(response => response.json())
                    .then(result => {{
                        updateAnalysisDisplay(result);
                    }})
                    .catch(error => {{
                        console.log('Analysis error:', error);
                    }});
                }}
            }}, 1000); // Wait 1 second after stopping typing
        }}
        
        function updateAnalysisDisplay(analysis) {{
            if (analysis.analysis_enabled) {{
                document.getElementById('current-belief').textContent = 
                    (analysis.current_belief || 0.5).toFixed(3);
                document.getElementById('evidence-value').textContent = 
                    (analysis.evidence_value || 0.5).toFixed(3);
                document.getElementById('prediction').textContent = 
                    (analysis.prediction?.prediction || 0.5).toFixed(3);
                
                const metrics = analysis.text_metrics || {{}};
                const resultsDiv = document.getElementById('analysis-results');
                resultsDiv.innerHTML = `
                    <p><strong>Text Analysis:</strong> ${{metrics.word_count || 0}} words, 
                    Complexity: ${{(metrics.complexity || 0).toFixed(2)}}, 
                    Bayesian Relevance: ${{(metrics.bayesian_score || 0).toFixed(2)}}</p>
                    <p><strong>Trend:</strong> ${{analysis.prediction?.trend || 'unknown'}}</p>
                `;
            }}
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
                    if (result.analysis && result.analysis.analysis_enabled) {{
                        showStatus(
                            `Entry saved with Bayesian analysis (Belief: ${{result.analysis.current_belief.toFixed(3)}})`, 
                            true
                        );
                    }}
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
                if (analysisEnabled) {{
                    document.getElementById('analysis-results').innerHTML = 
                        '<p>Start typing to see real-time cognitive analysis...</p>';
                    document.getElementById('current-belief').textContent = '0.500';
                    document.getElementById('evidence-value').textContent = '0.500';
                    document.getElementById('prediction').textContent = '0.500';
                }}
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
        
        // Initialize analysis on page load
        if (analysisEnabled) {{
            setTimeout(analyzeText, 1000);
        }}
    </script>
</body>
</html>'''


def main():
    """Run the integrated Bayesian Brain journal."""
    PORT = 8081
    
    print("🧠 Starting Enhanced Bayesian Brain Journal...")
    if BAYESIAN_BRAIN_AVAILABLE:
        print("✅ Real-time Bayesian analysis enabled")
    else:
        print("⚠️  Running in basic mode (install numpy for full analysis)")
    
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
        with socketserver.TCPServer(("", PORT), IntegratedJournalHandler) as httpd:
            httpd.serve_forever()
    except KeyboardInterrupt:
        print("\\n🧠 Enhanced journal stopped. Brain analysis data saved.")

if __name__ == "__main__":
    main()
