import subprocess
import json
import requests
import os
import sys

os.chdir('/app/self_improving_ai_2153')

print("=" * 60)
print("STEP 1: Staging files with git add")
print("=" * 60)
result = subprocess.run(['git', 'add', '.'], capture_output=True, text=True)
if result.returncode != 0:
    print(f"Error staging files: {result.stderr}")
    sys.exit(1)
print("✓ Files staged successfully")

print("\n" + "=" * 60)
print("STEP 2: Checking git status")
print("=" * 60)
result = subprocess.run(['git', 'status'], capture_output=True, text=True)
print(result.stdout)

print("\n" + "=" * 60)
print("STEP 3: Creating initial commit")
print("=" * 60)
commit_msg = 'Initial commit: Complete self-improving AI training infrastructure with Colab deployment ready'
result = subprocess.run(['git', 'commit', '-m', commit_msg], capture_output=True, text=True)
if result.returncode != 0:
    print(f"Warning/Error: {result.stderr}")
else:
    print("✓ Commit created successfully")
print(result.stdout)

print("\n" + "=" * 60)
print("STEP 4: Creating GitHub repository via REST API")
print("=" * 60)

token = "YOUR_GITHUB_TOKEN_HERE"
username = "guilh00009"
repo_name = "self-improving-ai-training"

url = "https://api.github.com/user/repos"
headers = {
    "Authorization": f"token {token}",
    "Accept": "application/vnd.github.v3+json"
}

payload = {
    "name": repo_name,
    "description": "Self-improving AI training system with continuous browser learning using Samful and nanochat models",
    "private": False,
    "auto_init": False
}

print(f"Creating repository: {repo_name}")
response = requests.post(url, json=payload, headers=headers)

if response.status_code == 201:
    repo_data = response.json()
    print(f"✓ Repository created successfully!")
    print(f"  Repository URL: {repo_data['html_url']}")
    print(f"  Clone URL: {repo_data['clone_url']}")
    repo_url = repo_data['clone_url']
elif response.status_code == 422:
    print(f"Repository already exists or validation error")
    repo_url = f"https://github.com/{username}/{repo_name}.git"
else:
    print(f"Error: {response.status_code}")
    print(f"Response: {response.text}")
    sys.exit(1)

print("\n" + "=" * 60)
print("STEP 5: Configuring git remote")
print("=" * 60)

result = subprocess.run(['git', 'remote', 'add', 'origin', repo_url], capture_output=True, text=True)
if 'already exists' in result.stderr:
    print("Remote already exists, removing and re-adding...")
    subprocess.run(['git', 'remote', 'remove', 'origin'], capture_output=True)
    subprocess.run(['git', 'remote', 'add', 'origin', repo_url], capture_output=True)

print(f"✓ Remote configured: {repo_url}")

print("\n" + "=" * 60)
print("STEP 6: Pushing to GitHub")
print("=" * 60)

result = subprocess.run(['git', 'push', '-u', 'origin', 'master'], capture_output=True, text=True)
print(result.stdout)
if result.returncode != 0:
    print(f"Push error: {result.stderr}")
    if 'remote rejected' in result.stderr or 'permission denied' in result.stderr:
        print("⚠ Permission issue - verify token has repo permissions")
else:
    print("✓ Push completed successfully")

print("\n" + "=" * 60)
print("STEP 7: Verifying repository")
print("=" * 60)

headers = {
    "Authorization": f"token {token}",
    "Accept": "application/vnd.github.v3+json"
}

verify_url = f"https://api.github.com/repos/{username}/{repo_name}"
response = requests.get(verify_url, headers=headers)

if response.status_code == 200:
    repo_info = response.json()
    print(f"✓ Repository verified successfully!")
    print(f"  Name: {repo_info['name']}")
    print(f"  URL: {repo_info['html_url']}")
    print(f"  Stars: {repo_info['stargazers_count']}")
    print(f"  Watchers: {repo_info['watchers_count']}")
else:
    print(f"Could not verify repository: {response.status_code}")

print("\n" + "=" * 60)
print("DEPLOYMENT COMPLETE")
print("=" * 60)