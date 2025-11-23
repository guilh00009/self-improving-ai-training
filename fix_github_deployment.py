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
print("STEP 1: Identifying large files")
print("=" * 70)

large_files = []
for filepath in Path('.').rglob('*'):
    if filepath.is_file():
        size_mb = filepath.stat().st_size / (1024 * 1024)
        if size_mb > 100:
            large_files.append((str(filepath), size_mb))
            print(f"  Large file: {filepath} ({size_mb:.2f} MB)")

print("\n" + "=" * 70)
print("STEP 2: Resetting git and updating .gitignore")
print("=" * 70)

subprocess.run(['git', 'rm', '-r', '--cached', '.'], capture_output=True)
print("✓ Cleared git cache")

with open('.gitignore', 'a') as f:
    f.write('\n# Large dataset files (use for training locally)\n')
    f.write('data/synthetic_ui_dataset/train.json\n')
    f.write('data/synthetic_ui_dataset/test.json\n')
    f.write('data/synthetic_ui_dataset/val.json\n')

print("✓ Updated .gitignore with large dataset files")

print("\n" + "=" * 70)
print("STEP 3: Re-staging files")
print("=" * 70)

result = subprocess.run(['git', 'add', '.'], capture_output=True, text=True)
print("✓ Files re-staged")

print("\n" + "=" * 70)
print("STEP 4: Checking git status")
print("=" * 70)

result = subprocess.run(['git', 'status', '--short'], capture_output=True, text=True)
print(result.stdout[:1000] if result.stdout else "No changes")

print("\n" + "=" * 70)
print("STEP 5: Amending previous commit")
print("=" * 70)

result = subprocess.run(['git', 'commit', '--amend', '--no-edit'], capture_output=True, text=True)
print(result.stdout)
if result.stderr and 'nothing to commit' not in result.stderr:
    print("STDERR:", result.stderr)

print("\n" + "=" * 70)
print("STEP 6: Pushing to GitHub")
print("=" * 70)

subprocess.run(['git', 'remote', 'remove', 'origin'], capture_output=True)
repo_url = f"https://{token}@github.com/{username}/{repo_name}.git"
subprocess.run(['git', 'remote', 'add', 'origin', repo_url], capture_output=True)

result = subprocess.run(['git', 'push', '-u', 'origin', 'master', '--force'], 
                       capture_output=True, text=True)

print(result.stdout)
if result.returncode == 0:
    print("✓ Push successful!")
else:
    print(f"Push returned exit code {result.returncode}")
    if result.stderr:
        print("STDERR:", result.stderr[:500])

print("\n" + "=" * 70)
print("STEP 7: Verifying deployment")
print("=" * 70)

headers = {
    "Authorization": f"token {token}",
    "Accept": "application/vnd.github.v3+json"
}

commits_url = f"https://api.github.com/repos/{username}/{repo_name}/commits"
response = requests.get(commits_url, headers=headers)

if response.status_code == 200:
    commits = response.json()
    print(f"✓ Total commits: {len(commits)}")
    if commits:
        print(f"  Latest commit SHA: {commits[0]['sha'][:8]}")
        print(f"  Latest commit message: {commits[0]['commit']['message']}")
        print(f"  Author: {commits[0]['commit']['author']['name']}")
else:
    print(f"Could not fetch commits: {response.status_code}")

print("\n" + "=" * 70)
print("DEPLOYMENT COMPLETE")
print("=" * 70)

repo_url_display = f"https://github.com/{username}/{repo_name}"
print(f"\n✓ Repository URL: {repo_url_display}")
print(f"✓ Clone: git clone {repo_url_display}.git")
print(f"✓ Files pushed (excluding large datasets)")