import subprocess
import sys
result = subprocess.run([sys.executable, "test_monitoring_framework.py"], cwd="/app/self_improving_ai_2153")
sys.exit(result.returncode)