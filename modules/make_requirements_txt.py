#!/usr/bin/env python3
import os
import ast
import pkg_resources

# --- Set the path to your repository here ---
repo_root = '/home/mtx/repos/c-projects/z-misc/bio-dir/instadeep-technical-test-1/instadeep-test-ml-engineer-Matt-London-1'  # <--- change this to your repo path

if not os.path.isdir(repo_root):
    print(f"Error: {repo_root} is not a valid directory")
    exit(1)

# Store all imported packages
imports = set()

# Walk through all Python files
for subdir, _, files in os.walk(repo_root):
    for file in files:
        if file.endswith('.py'):
            file_path = os.path.join(subdir, file)
            with open(file_path, 'r', encoding='utf-8') as f:
                try:
                    tree = ast.parse(f.read(), filename=file_path)
                    for node in ast.walk(tree):
                        if isinstance(node, ast.Import):
                            for n in node.names:
                                imports.add(n.name.split('.')[0])
                        elif isinstance(node, ast.ImportFrom):
                            if node.module:
                                imports.add(node.module.split('.')[0])
                except Exception as e:
                    print(f"Failed to parse {file_path}: {e}")

# Optional: remove standard library modules
std_libs = set(pkg_resources.stdlib_list()) if hasattr(pkg_resources, "stdlib_list") else set()
imports = sorted(i for i in imports if i not in std_libs)

# Write to requirements.txt
output_file = os.path.join(repo_root, 'requirements.txt')
with open(output_file, 'w') as f:
    for package in imports:
        f.write(f"{package}\n")

print(f"requirements.txt generated at: {output_file}")
print("Detected packages:")
for package in imports:
    print(package)
