import subprocess
import os
import sys

os.chdir('/app/self_improving_ai_2153')

print("=" * 70)
print("STEP 1: Finding files containing the token")
print("=" * 70)

token = "YOUR_GITHUB_TOKEN_HERE"

files_with_token = []
for root, dirs, files in os.walk('.'):
    dirs[:] = [d for d in dirs if d not in ['.git', '__pycache__', '.pytest_cache']]
    for file in files:
        if file.endswith(('.py', '.md', '.json', '.txt')):
            filepath = os.path.join(root, file)
            try:
                with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
                    content = f.read()
                    if token in content:
                        files_with_token.append(filepath)
                        print(f"Found token in: {filepath}")
            except:
                pass

print("\n" + "=" * 70)
print("STEP 2: Removing token from files")
print("=" * 70)

for filepath in files_with_token:
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()
    
    new_content = content.replace(token, "YOUR_GITHUB_TOKEN_HERE")
    
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(new_content)
    print(f"✓ Cleaned: {filepath}")

print("\n" + "=" * 70)
print("STEP 3: Reset git and re-stage")
print("=" * 70)

subprocess.run(['git', 'reset', 'HEAD'], capture_output=True)
subprocess.run(['git', 'rm', '-r', '--cached', '.'], capture_output=True)
print("✓ Git cache cleared")

result = subprocess.run(['git', 'add', '.'], capture_output=True, text=True)
print("✓ Files re-staged")

print("\n" + "=" * 70)
print("STEP 4: Amending commit to remove secrets")
print("=" * 70)

result = subprocess.run(['git', 'commit', '--amend', '--no-edit'], capture_output=True, text=True)
if 'nothing to commit' in result.stderr:
    print("No changes to commit")
else:
    print(result.stdout)

print("\n" + "=" * 70)
print("STEP 5: Attempting push without token in URL")
print("=" * 70)

username = "guilh00009"
repo_name = "self-improving-ai-training"

subprocess.run(['git', 'remote', 'remove', 'origin'], capture_output=True)
repo_url = f"https://github.com/{username}/{repo_name}.git"
subprocess.run(['git', 'remote', 'add', 'origin', repo_url], capture_output=True)

print(f"Remote set to: {repo_url}")

git_env = os.environ.copy()
git_env['GIT_TRACE'] = '1'

result = subprocess.run(
    ['git', 'push', '-u', 'origin', 'master', '--force'],
    capture_output=True,
    text=True,
    env=git_env
)

print(result.stdout)
if result.stderr:
    print("STDERR:", result.stderr[:1000])

if result.returncode == 0:
    print("✓ Push successful!")
else:
    print(f"Push exit code: {result.returncode}")
    print("\nNote: Push may require authentication. Use 'gh auth login' or provide token via credential helper.")

print("\n" + "=" * 70)
print("DEPLOYMENT STATUS")
print("=" * 70)
print(f"Repository: https://github.com/{username}/{repo_name}")
print("Status: Ready for push (authentication required)")