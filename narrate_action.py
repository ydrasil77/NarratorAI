#!/usr/bin/env python3
"""
Narrator Action Wrapper
-----------------------
Wraps a shell command with Narrator AI commentary.
Usage: python3 narrate_action.py "description of task" "shell command to execute"
"""

import sys
import os
import subprocess
import random

# Add script directory to path to find narrator_ai
script_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.append(script_dir)

from narrator_ai import NarratorAI

def main():
    if len(sys.argv) < 3:
        print("Usage: python3 narrate_action.py <description> <command>")
        sys.exit(1)

    description = sys.argv[1]
    command = sys.argv[2]
    
    ai = NarratorAI(auto_speak=True)
    
    # Pre-execution commentary
    starts = [
        f"Right then, let's proceed with {description}.",
        f"I shall now attempt to {description}.",
        f"Commencing {description}, do hold on.",
        f"It is time to {description}. Let's see how this goes.",
        f"Initiating {description} sequence."
    ]
    ai.speak(random.choice(starts))
    
    # Execute command
    print(f"--- Executing: {command} ---")
    process = subprocess.run(command, shell=True)
    
    # Post-execution commentary
    if process.returncode == 0:
        successes = [
            f"Splendid! {description} was successful.",
            f"Excellent, {description} completed without a hitch.",
            f"There we are. {description} is done.",
            f"Success! {description} has been handled.",
            f"A job well done with {description}, if I do say so myself."
        ]
        ai.speak(random.choice(successes))
    else:
        failures = [
            f"Oh bother. It seems there was an error while {description}.",
            f"Regrettably, {description} did not go as planned.",
            f"Something has gone awry with {description}.",
            f"I'm afraid {description} encountered a stumbling block.",
            f"Drat. {description} failed."
        ]
        ai.speak(random.choice(failures))
    
    sys.exit(process.returncode)

if __name__ == "__main__":
    main()
