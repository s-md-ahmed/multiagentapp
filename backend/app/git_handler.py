import os
import re
import git

GITHUB_URL = re.compile(r"https://github\.com/[A-Za-z0-9-]+/[A-Za-z0-9_.-]+/?")
SKIP_DIRS = {'.git', 'node_modules', '.venv', 'build', 'dist'}
EXTENSIONS = ('.py', '.js', '.ts', '.cpp', '.java', '.jsx', '.html', '.css')

def clone_repo_to_temp(repo_url: str, temp_dir: str):
    repo_url = repo_url.strip()
    if not GITHUB_URL.fullmatch(repo_url):
        raise ValueError("Enter a URL like https://github.com/owner/repo")

    git.Repo.clone_from(repo_url, temp_dir, depth=1)

    target_files = []
    for root, dirs, files in os.walk(temp_dir):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        for file in files:
            path = os.path.join(root, file)
            # Symlinks can point to files outside the repo, so skip them
            if os.path.islink(path):
                continue
            # .ipynb left out to prevent JSON bloat and token crashes
            if file.endswith(EXTENSIONS):
                target_files.append(path)

    return target_files
