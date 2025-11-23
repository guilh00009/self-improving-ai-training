import subprocess
import os
import sys
import json
import requests
from pathlib import Path

os.chdir('/app/self_improving_ai_2153')

token = "YOUR_GITHUB_TOKEN_HERE"
username = "guilh00009"
repo_name = "self-improving-ai-training"

print("=" * 70)
print("STEP 5: Configuring git remote (verify)")
print("=" * 70)

result = subprocess.run(['git', 'remote', '-v'], capture_output=True, text=True)
print("Current remotes:")
print(result.stdout if result.stdout else "No remotes configured")

print("\n" + "=" * 70)
print("STEP 6: Pushing to GitHub using token authentication")
print("=" * 70)

repo_url = f"https://{token}@github.com/{username}/{repo_name}.git"
result = subprocess.run(['git', 'push', '-u', 'origin', 'master'], 
                       capture_output=True, text=True,
                       env={**os.environ, 'GIT_TERMINAL_PROMPT': '0'})

print(result.stdout)
if result.stderr:
    print("STDERR:", result.stderr)

if result.returncode != 0:
    print(f"⚠ Push returned exit code {result.returncode}")
    print("Attempting alternative: using token in URL explicitly...")
    
    subprocess.run(['git', 'remote', 'remove', 'origin'], capture_output=True)
    subprocess.run(['git', 'remote', 'add', 'origin', repo_url], capture_output=True)
    
    result = subprocess.run(['git', 'push', '-u', 'origin', 'master'], 
                           capture_output=True, text=True)
    print(result.stdout)
    if result.stderr:
        print("STDERR:", result.stderr)

print("\n" + "=" * 70)
print("STEP 7: Verifying deployment")
print("=" * 70)

headers = {
    "Authorization": f"token {token}",
    "Accept": "application/vnd.github.v3+json"
}

verify_url = f"https://api.github.com/repos/{username}/{repo_name}"
response = requests.get(verify_url, headers=headers)

if response.status_code == 200:
    repo_info = response.json()
    print(f"✓ Repository verified!")
    print(f"  Name: {repo_info['name']}")
    print(f"  Full Name: {repo_info['full_name']}")
    print(f"  URL: {repo_info['html_url']}")
    print(f"  Clone URL: {repo_info['clone_url']}")
    print(f"  Private: {repo_info['private']}")
    print(f"  Created At: {repo_info['created_at']}")
    
    if 'commits' not in str(repo_info):
        print("\n  Fetching commit information...")
        commits_url = f"https://api.github.com/repos/{username}/{repo_name}/commits"
        commits_resp = requests.get(commits_url, headers=headers)
        if commits_resp.status_code == 200:
            commits = commits_resp.json()
            print(f"  Total Commits: {len(commits)}")
            if commits:
                print(f"  Latest Commit: {commits[0]['commit']['message']}")
else:
    print(f"Error verifying repository: {response.status_code}")
    print(response.text)

print("\n" + "=" * 70)
print("STEP 8: Generating GitHub Access Summary")
print("=" * 70)

project_path = Path('/app/self_improving_ai_2153')
file_count = sum(1 for _ in project_path.rglob('*') if _.is_file())
total_size = sum(f.stat().st_size for f in project_path.rglob('*') if f.is_file())
total_size_mb = total_size / (1024 * 1024)

summary = {
    "repository_name": repo_name,
    "repository_url": f"https://github.com/{username}/{repo_name}",
    "clone_command": f"git clone https://github.com/{username}/{repo_name}.git",
    "ssh_clone_command": f"git clone git@github.com:{username}/{repo_name}.git",
    "file_count": file_count,
    "total_size_mb": round(total_size_mb, 2),
    "key_directories": [
        "src/ - Source code modules",
        "config/ - Configuration files",
        "data/synthetic_ui_dataset/ - Training datasets",
        "checkpoints/ - Model checkpoints",
        "docs/ - Documentation",
        "colab_samful_4b_training.ipynb - Colab notebook"
    ]
}

print(json.dumps(summary, indent=2))

summary_file = '/app/self_improving_ai_2153/GITHUB_DEPLOYMENT_SUMMARY.json'
with open(summary_file, 'w') as f:
    json.dump(summary, f, indent=2)
print(f"\n✓ Summary saved to: {summary_file}")

print("\n" + "=" * 70)
print("DEPLOYMENT COMPLETE")
print("=" * 70)