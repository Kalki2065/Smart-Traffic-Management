"""RUDRA AI Traffic Brain launcher.
Run: python run.py
"""
import subprocess, sys
subprocess.check_call([sys.executable, '-m', 'streamlit', 'run', 'app/dashboard.py'])
