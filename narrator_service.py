#!/usr/bin/env python3
"""
Narrator Service Daemon
Starts the Narrator AI in daemon mode.
"""
import sys
import os

# Add the directory containing narrator_ai.py to sys.path
script_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.append(script_dir)

if __name__ == "__main__":
    # Change to script directory to ensure relative paths work
    os.chdir(script_dir)
    
    # Run narrator_ai.py with --daemon flag
    os.system("python3 narrator_ai.py --daemon")
