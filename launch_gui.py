#!/usr/bin/env python3
"""
Launcher for the Bayesian Brain Journal GUI

Tries tkinter GUI first, falls back to web-based GUI if tkinter fails.
"""

import sys
import os
from pathlib import Path

def try_tkinter_gui():
    """Try to launch the tkinter-based GUI."""
    try:
        # Add the data directory to the Python path
        current_dir = Path(__file__).parent
        data_dir = current_dir / 'data'
        sys.path.insert(0, str(data_dir))
        
        from journal_gui import BayesianBrainJournalGUI
        
        print("🧠 Starting Bayesian Brain Journal GUI (tkinter)...")
        app = BayesianBrainJournalGUI()
        app.run()
        return True
        
    except ImportError as e:
        print(f"Tkinter GUI not available: {e}")
        return False
    except Exception as e:
        print(f"Error with tkinter GUI: {e}")
        return False

def launch_web_gui():
    """Launch the web-based GUI with real-time analysis."""
    try:
        current_dir = Path(__file__).parent
        data_dir = current_dir / 'data'
        sys.path.insert(0, str(data_dir))
        
        # Try enhanced version with Bayesian analysis first
        try:
            from integrated_journal import main as integrated_main
            print("🧠 Starting Enhanced Bayesian Brain Journal...")
            integrated_main()
        except ImportError:
            # Fall back to simple version
            from simple_web_journal import main as web_main
            print("🧠 Starting Basic Web Journal...")
            web_main()
        
    except Exception as e:
        print(f"Error starting web GUI: {e}")
        sys.exit(1)

if __name__ == "__main__":
    print("🧠 Bayesian Brain Journal Launcher")
    print("Trying GUI options...")
    
    # Try tkinter first
    if not try_tkinter_gui():
        print("\n📱 Falling back to web-based interface...")
        launch_web_gui()
