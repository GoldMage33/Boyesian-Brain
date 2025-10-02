# Bayesian Brain Journal GUI - Quick Start Guide

## 🚀 Launch the GUI

### Easy Launch (Recommended)
```bash
# macOS/Linux
./start_journal.sh

# Windows
start_journal.bat
```

### Manual Launch
```bash
python3 launch_gui.py
```

## 📝 Using the GUI

### Daily Entry Workflow
1. **Start the GUI** - Launch using one of the methods above
2. **Check the date** - The current date is automatically selected
3. **Fill in sections**:
   - **Observations & Insights**: Daily thoughts and discoveries
   - **Learning & Research**: New concepts and research
   - **Connections & Patterns**: Links to previous ideas
   - **Questions & Hypotheses**: New questions to explore
   - **Practical Applications**: Real-world applications
4. **Add metadata**:
   - Select your **mood/energy level**
   - Choose **confidence level** for your insights
   - Add **tags** using suggestions or custom ones
5. **Save your entry** - Click "💾 Save Entry"

### Key Features

#### 🏷️ Smart Tagging
- Click suggested tags to add them automatically
- Common tags: `#bayesian-brain`, `#prediction-error`, `#active-inference`
- Custom tags: Type any tag with `#` prefix

#### 📅 Date Management
- Auto-loads today's entry if it exists
- Use "Select Date" to work on different days
- Format: YYYY-MM-DD (e.g., 2025-10-02)

#### 💾 Auto-Save
- Automatically saves to temp file every 30 seconds
- Manual save creates permanent markdown file
- No data loss protection

#### 👁️ Preview Mode
- Click "👁️ Preview" to see formatted markdown
- Check formatting before saving
- Useful for reviewing structure

#### 📂 File Operations
- **Load Entry**: Open existing markdown files
- **Save Entry**: Create new markdown file
- **Clear All**: Reset all fields (with confirmation)

## 🛠️ Configuration

Edit `data/gui_config.json` to customize:
- Available tags
- Mood options  
- Confidence levels
- Auto-save interval
- Window size

## 🔧 Troubleshooting

### GUI Won't Start
```bash
# Check Python installation
python3 --version

# Check tkinter availability
python3 -c "import tkinter; print('tkinter OK')"
```

### Missing tkinter
- **macOS**: Should be included with Python
- **Ubuntu/Debian**: `sudo apt-get install python3-tk`
- **CentOS/RHEL**: `sudo yum install tkinter`
- **Windows**: Reinstall Python with tkinter option

### File Not Found Errors
- Ensure you're running from the journal root directory
- Check that `daily/`, `data/`, and `templates/` folders exist

## 📁 Generated Files

The GUI creates files in these locations:
- **Daily entries**: `daily/YYYY-MM-DD-entry.md`
- **Auto-save backup**: `data/temp_entry.md`
- **Configuration**: `data/gui_config.json`

## 🎯 Tips for Success

### Daily Routine
1. Launch GUI first thing in morning
2. Quick notes throughout the day
3. Complete entry in evening
4. Review and refine before saving

### Effective Tagging
- Use consistent tags for better analysis
- Mix specific (`#prediction-error`) and general (`#learning`) tags
- Create your own tag system over time

### Quality Entries
- Write for your future self
- Include specific examples and observations
- Link to previous entries when relevant
- Ask questions to guide future research

## 🔗 Integration

The GUI integrates with:
- **Analysis notebooks**: Data automatically available for analysis
- **Templates**: Structure matches markdown templates
- **Version control**: Files ready for git tracking

## 🆘 Support

If you encounter issues:
1. Check this guide first
2. Verify Python and tkinter installation
3. Check file permissions in journal directory
4. Try manual template method as backup

---
**Happy journaling!** 🧠✍️
