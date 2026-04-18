import subprocess
import sys

# Run debug_selector.py with a timeout
try:
    result = subprocess.run([sys.executable, "debug_selector.py"],
                          capture_output=True,
                          text=True,
                          timeout=25)
    print(result.stdout)
    if result.stderr:
        print("STDERR:", result.stderr)
except subprocess.TimeoutExpired:
    print("Script timed out after 25 seconds (expected - browser was kept open)")
except Exception as e:
    print(f"Error: {e}")
