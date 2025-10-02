#!/usr/bin/env python3
"""
Bayesian Brain Journal - Daily Input GUI

A simple GUI application for creating daily journal entries with structured input fields.
"""

import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext, filedialog
from datetime import datetime, date
import os
from pathlib import Path
import json
import re

class BayesianBrainJournalGUI:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Bayesian Brain Journal - Daily Input")
        self.root.geometry("800x900")
        self.root.configure(bg='#f0f0f0')
        
        # Set up paths
        self.journal_root = Path(__file__).parent.parent
        self.daily_path = self.journal_root / 'daily'
        self.templates_path = self.journal_root / 'templates'
        
        # Create daily directory if it doesn't exist
        self.daily_path.mkdir(exist_ok=True)
        
        # Load configuration
        self.config = self.load_config()
        
        # Create GUI
        self.create_widgets()
        self.load_entry_for_today()
        
    def load_config(self):
        """Load or create configuration file."""
        config_file = self.journal_root / 'data' / 'gui_config.json'
        default_config = {
            'tags': ['bayesian-brain', 'prediction-error', 'active-inference', 'free-energy', 
                    'hierarchical-processing', 'attention', 'learning', 'memory', 'perception'],
            'moods': ['Energetic', 'Focused', 'Curious', 'Contemplative', 'Frustrated', 
                     'Excited', 'Calm', 'Confused', 'Inspired'],
            'confidence_levels': ['High', 'Medium', 'Low'],
            'auto_save_interval': 30000  # 30 seconds
        }
        
        try:
            if config_file.exists():
                with open(config_file, 'r') as f:
                    config = json.load(f)
                # Merge with defaults for any missing keys
                for key, value in default_config.items():
                    if key not in config:
                        config[key] = value
                return config
            else:
                # Create config directory and file
                config_file.parent.mkdir(exist_ok=True)
                with open(config_file, 'w') as f:
                    json.dump(default_config, f, indent=2)
                return default_config
        except Exception as e:
            print(f"Error loading config: {e}")
            return default_config
    
    def create_widgets(self):
        """Create the main GUI widgets."""
        # Main frame with scrollbar
        main_canvas = tk.Canvas(self.root, bg='#f0f0f0')
        scrollbar = ttk.Scrollbar(self.root, orient="vertical", command=main_canvas.yview)
        scrollable_frame = ttk.Frame(main_canvas)
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: main_canvas.configure(scrollregion=main_canvas.bbox("all"))
        )
        
        main_canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        main_canvas.configure(yscrollcommand=scrollbar.set)
        
        # Header
        header_frame = ttk.Frame(scrollable_frame)
        header_frame.pack(fill='x', padx=10, pady=5)
        
        title_label = tk.Label(header_frame, text="🧠 Bayesian Brain Journal", 
                              font=('Arial', 18, 'bold'), bg='#f0f0f0', fg='#2c3e50')
        title_label.pack()
        
        subtitle_label = tk.Label(header_frame, text="Daily Entry Input", 
                                 font=('Arial', 12), bg='#f0f0f0', fg='#7f8c8d')
        subtitle_label.pack()
        
        # Date selection
        date_frame = ttk.LabelFrame(scrollable_frame, text="Date", padding=10)
        date_frame.pack(fill='x', padx=10, pady=5)
        
        self.date_var = tk.StringVar(value=datetime.now().strftime('%Y-%m-%d'))
        date_entry = ttk.Entry(date_frame, textvariable=self.date_var, font=('Arial', 11))
        date_entry.pack(fill='x')
        
        date_button = ttk.Button(date_frame, text="Select Date", command=self.select_date)
        date_button.pack(pady=(5, 0))
        
        # Quick metadata
        metadata_frame = ttk.LabelFrame(scrollable_frame, text="Quick Info", padding=10)
        metadata_frame.pack(fill='x', padx=10, pady=5)
        
        # Mood and Energy
        mood_frame = ttk.Frame(metadata_frame)
        mood_frame.pack(fill='x', pady=2)
        
        ttk.Label(mood_frame, text="Mood/Energy:").pack(side='left')
        self.mood_var = tk.StringVar()
        mood_combo = ttk.Combobox(mood_frame, textvariable=self.mood_var, 
                                 values=self.config['moods'], width=15)
        mood_combo.pack(side='right')
        
        # Confidence Level
        confidence_frame = ttk.Frame(metadata_frame)
        confidence_frame.pack(fill='x', pady=2)
        
        ttk.Label(confidence_frame, text="Confidence Level:").pack(side='left')
        self.confidence_var = tk.StringVar()
        confidence_combo = ttk.Combobox(confidence_frame, textvariable=self.confidence_var,
                                       values=self.config['confidence_levels'], width=15)
        confidence_combo.pack(side='right')
        
        # Main content sections
        self.create_content_sections(scrollable_frame)
        
        # Tags section
        tags_frame = ttk.LabelFrame(scrollable_frame, text="Tags", padding=10)
        tags_frame.pack(fill='x', padx=10, pady=5)
        
        self.tags_var = tk.StringVar()
        tags_entry = ttk.Entry(tags_frame, textvariable=self.tags_var, font=('Arial', 11))
        tags_entry.pack(fill='x')
        
        # Suggested tags
        suggested_frame = ttk.Frame(tags_frame)
        suggested_frame.pack(fill='x', pady=(5, 0))
        
        ttk.Label(suggested_frame, text="Suggested:").pack(side='left')
        for tag in self.config['tags'][:6]:  # Show first 6 tags
            tag_button = ttk.Button(suggested_frame, text=f"#{tag}", 
                                   command=lambda t=tag: self.add_tag(t),
                                   style='Tag.TButton')
            tag_button.pack(side='left', padx=2)
        
        # Action buttons
        button_frame = ttk.Frame(scrollable_frame)
        button_frame.pack(fill='x', padx=10, pady=10)
        
        save_button = ttk.Button(button_frame, text="💾 Save Entry", 
                                command=self.save_entry, style='Accent.TButton')
        save_button.pack(side='left', padx=5)
        
        load_button = ttk.Button(button_frame, text="📂 Load Entry", 
                                command=self.load_entry)
        load_button.pack(side='left', padx=5)
        
        clear_button = ttk.Button(button_frame, text="🗑️ Clear All", 
                                 command=self.clear_all)
        clear_button.pack(side='left', padx=5)
        
        preview_button = ttk.Button(button_frame, text="👁️ Preview", 
                                   command=self.preview_entry)
        preview_button.pack(side='right', padx=5)
        
        # Pack scrollbar and canvas
        main_canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Configure styles
        self.configure_styles()
        
        # Auto-save timer
        self.auto_save_timer()
    
    def create_content_sections(self, parent):
        """Create the main content input sections."""
        sections = [
            ("Observations & Insights", "observations", 
             "Daily observations about Bayesian brain phenomena, thoughts, or experiences"),
            ("Learning & Research", "learning", 
             "New concepts learned, papers read, or research progress"),
            ("Connections & Patterns", "connections", 
             "Links between today's insights and previous entries"),
            ("Questions & Hypotheses", "questions", 
             "New questions arising or hypotheses to explore"),
            ("Practical Applications", "applications", 
             "How today's insights might apply to real-world scenarios")
        ]
        
        self.content_vars = {}
        
        for title, key, placeholder in sections:
            frame = ttk.LabelFrame(parent, text=title, padding=10)
            frame.pack(fill='both', expand=True, padx=10, pady=5)
            
            text_widget = scrolledtext.ScrolledText(frame, height=6, wrap='word',
                                                   font=('Arial', 10))
            text_widget.pack(fill='both', expand=True)
            text_widget.insert('1.0', f"<!-- {placeholder} -->\n\n")
            
            self.content_vars[key] = text_widget
    
    def configure_styles(self):
        """Configure custom styles for the GUI."""
        style = ttk.Style()
        
        # Configure button styles
        style.configure('Accent.TButton', font=('Arial', 11, 'bold'))
        style.configure('Tag.TButton', font=('Arial', 9))
    
    def add_tag(self, tag):
        """Add a tag to the tags field."""
        current_tags = self.tags_var.get()
        if current_tags:
            if tag not in current_tags:
                self.tags_var.set(f"{current_tags}, #{tag}")
        else:
            self.tags_var.set(f"#{tag}")
    
    def select_date(self):
        """Open a simple date selection dialog."""
        # For simplicity, just show an input dialog
        from tkinter import simpledialog
        date_str = simpledialog.askstring("Select Date", 
                                         "Enter date (YYYY-MM-DD):",
                                         initialvalue=self.date_var.get())
        if date_str:
            try:
                # Validate date format
                datetime.strptime(date_str, '%Y-%m-%d')
                self.date_var.set(date_str)
                self.load_entry_for_date(date_str)
            except ValueError:
                messagebox.showerror("Invalid Date", "Please enter date in YYYY-MM-DD format")
    
    def load_entry_for_today(self):
        """Load entry for today's date if it exists."""
        today = datetime.now().strftime('%Y-%m-%d')
        self.load_entry_for_date(today)
    
    def load_entry_for_date(self, date_str):
        """Load entry for a specific date."""
        filename = f"{date_str}-entry.md"
        filepath = self.daily_path / filename
        
        if filepath.exists():
            try:
                with open(filepath, 'r', encoding='utf-8') as f:
                    content = f.read()
                self.parse_and_load_content(content)
                messagebox.showinfo("Loaded", f"Entry for {date_str} loaded successfully!")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to load entry: {e}")
    
    def parse_and_load_content(self, content):
        """Parse markdown content and load into GUI fields."""
        lines = content.split('\n')
        current_section = None
        section_content = {}
        
        # Initialize all sections
        sections = ['observations', 'learning', 'connections', 'questions', 'applications']
        for section in sections:
            section_content[section] = []
        
        # Parse content
        for line in lines:
            if line.startswith('## Observations & Insights'):
                current_section = 'observations'
            elif line.startswith('## Learning & Research'):
                current_section = 'learning'
            elif line.startswith('## Connections & Patterns'):
                current_section = 'connections'
            elif line.startswith('## Questions & Hypotheses'):
                current_section = 'questions'
            elif line.startswith('## Practical Applications'):
                current_section = 'applications'
            elif line.startswith('**Mood/Energy:**'):
                mood = line.replace('**Mood/Energy:**', '').strip()
                self.mood_var.set(mood)
            elif line.startswith('**Tags:**'):
                tags = line.replace('**Tags:**', '').strip()
                self.tags_var.set(tags)
            elif current_section and not line.startswith('#') and not line.startswith('**'):
                if line.strip():  # Skip empty lines
                    section_content[current_section].append(line)
        
        # Load content into text widgets
        for section, widget in self.content_vars.items():
            widget.delete('1.0', tk.END)
            if section in section_content and section_content[section]:
                content_text = '\n'.join(section_content[section])
                widget.insert('1.0', content_text)
    
    def save_entry(self):
        """Save the current entry to a markdown file."""
        try:
            date_str = self.date_var.get()
            filename = f"{date_str}-entry.md"
            filepath = self.daily_path / filename
            
            # Generate markdown content
            content = self.generate_markdown_content()
            
            # Save to file
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(content)
            
            messagebox.showinfo("Saved", f"Entry saved to {filename}")
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save entry: {e}")
    
    def generate_markdown_content(self):
        """Generate markdown content from GUI inputs."""
        date_str = self.date_var.get()
        
        content = f"# Daily Entry - {date_str}\n\n"
        
        # Add content sections
        sections = [
            ("Observations & Insights", "observations"),
            ("Learning & Research", "learning"),
            ("Connections & Patterns", "connections"),
            ("Questions & Hypotheses", "questions"),
            ("Practical Applications", "applications")
        ]
        
        for title, key in sections:
            content += f"## {title}\n"
            text_content = self.content_vars[key].get('1.0', tk.END).strip()
            # Remove placeholder comments
            text_content = re.sub(r'<!-- .* -->\n*', '', text_content)
            if text_content:
                content += f"{text_content}\n\n"
            else:
                content += "<!-- Add your content here -->\n\n"
        
        # Add metadata
        content += "---\n"
        content += f"**Tags:** {self.tags_var.get()}\n"
        content += f"**Mood/Energy:** {self.mood_var.get()}\n"
        content += f"**Confidence Level:** {self.confidence_var.get()}\n"
        content += "**Related Entries:** \n"
        
        return content
    
    def load_entry(self):
        """Load an existing entry from file."""
        filepath = filedialog.askopenfilename(
            initialdir=self.daily_path,
            title="Select Entry to Load",
            filetypes=[("Markdown files", "*.md"), ("All files", "*.*")]
        )
        
        if filepath:
            try:
                with open(filepath, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                # Extract date from filename
                filename = Path(filepath).name
                date_match = re.search(r'(\d{4}-\d{2}-\d{2})', filename)
                if date_match:
                    self.date_var.set(date_match.group(1))
                
                self.parse_and_load_content(content)
                messagebox.showinfo("Loaded", f"Entry loaded from {Path(filepath).name}")
                
            except Exception as e:
                messagebox.showerror("Error", f"Failed to load entry: {e}")
    
    def clear_all(self):
        """Clear all input fields."""
        if messagebox.askyesno("Clear All", "Are you sure you want to clear all fields?"):
            # Clear text widgets
            for widget in self.content_vars.values():
                widget.delete('1.0', tk.END)
            
            # Clear other fields
            self.tags_var.set("")
            self.mood_var.set("")
            self.confidence_var.set("")
            
            # Reset date to today
            self.date_var.set(datetime.now().strftime('%Y-%m-%d'))
    
    def preview_entry(self):
        """Show a preview of the generated markdown."""
        content = self.generate_markdown_content()
        
        # Create preview window
        preview_window = tk.Toplevel(self.root)
        preview_window.title("Entry Preview")
        preview_window.geometry("600x500")
        
        text_widget = scrolledtext.ScrolledText(preview_window, wrap='word', 
                                               font=('Courier', 10))
        text_widget.pack(fill='both', expand=True, padx=10, pady=10)
        text_widget.insert('1.0', content)
        text_widget.config(state='disabled')
    
    def auto_save_timer(self):
        """Auto-save functionality (saves to temp file)."""
        try:
            # Save to temporary file
            temp_file = self.journal_root / 'data' / 'temp_entry.md'
            temp_file.parent.mkdir(exist_ok=True)
            
            content = self.generate_markdown_content()
            with open(temp_file, 'w', encoding='utf-8') as f:
                f.write(content)
                
        except Exception:
            pass  # Silently fail for auto-save
        
        # Schedule next auto-save
        self.root.after(self.config['auto_save_interval'], self.auto_save_timer)
    
    def run(self):
        """Start the GUI application."""
        self.root.mainloop()

def main():
    """Main function to run the GUI."""
    app = BayesianBrainJournalGUI()
    app.run()

if __name__ == "__main__":
    main()
