#!/usr/bin/env python3
import os
import sys
import argparse
from pathspec import PathSpec

# ---------------------- Utility Functions ---------------------- #

def is_hidden(path: str) -> bool:
    """Return True if the file or any of its parent directories starts with '.'."""
    for part in os.path.normpath(path).split(os.sep):
        if part.startswith("."):
            return True
    return False

def load_gitignore_spec(folder: str):
    """Load and compile .gitignore from a given folder, if present."""
    gitignore_path = os.path.join(folder, ".gitignore")
    if not os.path.isfile(gitignore_path):
        return None
    try:
        with open(gitignore_path, "r", encoding="utf-8", errors="ignore") as f:
            patterns = f.read().splitlines()
        return PathSpec.from_lines("gitwildmatch", patterns)
    except Exception as e:
        print(f"[Warning] Could not read {gitignore_path}: {e}", file=sys.stderr)
        return None

def collect_gitignore_specs(paths: list[str]):
    """Recursively collect .gitignore PathSpec objects for all folders in given paths."""
    specs = {}
    base = os.getcwd()
    base_spec = load_gitignore_spec(base)
    if base_spec:
        specs[base] = base_spec

    for path in paths:
        if os.path.isdir(path):
            for root, dirs, files in os.walk(path):
                # skip hidden directories entirely
                if is_hidden(root):
                    continue
                if ".gitignore" in files:
                    spec = load_gitignore_spec(root)
                    if spec:
                        specs[root] = spec
        elif os.path.isfile(path):
            folder = os.path.dirname(os.path.abspath(path))
            if not is_hidden(folder) and ".gitignore" in os.listdir(folder):
                spec = load_gitignore_spec(folder)
                if spec:
                    specs[folder] = spec
    return specs

def is_ignored_by_gitignore(filepath: str, specs: dict[str, PathSpec]):
    """Check if the file matches any loaded .gitignore PathSpec."""
    abs_path = os.path.abspath(filepath)
    for folder, spec in specs.items():
        try:
            rel_path = os.path.relpath(abs_path, folder)
            posix_rel_path = rel_path.replace(os.sep, "/")
            if spec.match_file(posix_rel_path):
                return True
        except ValueError:
            continue
    return False

# ---------------------- Filtering Logic ---------------------- #

# Add common lockfiles, binaries, or large metadata files you want to skip by default
DEFAULT_EXCLUDES = {
    "package-lock.json", 
    "yarn.lock", 
    "pnpm-lock.yaml", 
    "poetry.lock", 
    "Cargo.lock"
}

def should_exclude(filepath: str, specs: dict[str, PathSpec], excludes: set[str]):
    """Determine whether a file or folder should be excluded."""
    filename = os.path.basename(filepath)

    # Explicit excludes (exact filename match or path match)
    if filename in excludes or filepath in excludes or filename in DEFAULT_EXCLUDES:
        return True

    # Ignore hidden files/folders
    if filename.startswith(".") or is_hidden(filepath):
        return True

    # Ignore per .gitignore
    if is_ignored_by_gitignore(filepath, specs):
        return True

    return False

# ---------------------- File Operations ---------------------- #

def read_file(filepath: str):
    """Read file contents safely."""
    try:
        with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
            return f.read()
    except Exception as e:
        return f"[Error reading file: {e}]"

def process_file(filepath: str, specs: dict[str, PathSpec], excludes: set[str], output_lines: list[str]):
    """Add formatted file contents to output list."""
    if should_exclude(filepath, specs, excludes):
        return
    output_lines.append(filepath)
    output_lines.append(read_file(filepath))
    output_lines.append("--- END OF FILE ---\n")

def process_folder(folder: str, specs: dict[str, PathSpec], excludes: set[str], output_lines: list[str]):
    """Recursively process all files in a folder."""
    for root, dirs, files in os.walk(folder):
        # Skip hidden directories
        dirs[:] = [d for d in dirs if not d.startswith(".")]
        for name in files:
            filepath = os.path.join(root, name)
            if not should_exclude(filepath, specs, excludes):
                process_file(filepath, specs, excludes, output_lines)

# ---------------------- Main Entry Point ---------------------- #

def main():
    parser = argparse.ArgumentParser(
        description="Print or save contents of files/folders, respecting .gitignore and hidden files, with optional exclusions."
    )
    parser.add_argument("paths", nargs="+", help="Files or folders to include")
    parser.add_argument("--exclude", "-x", nargs="*", default=[], help="Files or folders to exclude explicitly")
    parser.add_argument("--output", "-o", help="Path to output file (default: print to stdout)")
    args = parser.parse_args()

    input_paths = [os.path.abspath(p) for p in args.paths]
    excludes = {os.path.abspath(e) for e in args.exclude}
    exclude_filenames = {os.path.basename(e) for e in args.exclude}

    # Combine both full paths & filenames in exclude set
    all_excludes = excludes.union(exclude_filenames)

    specs = collect_gitignore_specs(input_paths)
    output_lines = []

    for path in input_paths:
        if should_exclude(path, specs, all_excludes):
            continue
        if os.path.isfile(path):
            process_file(path, specs, all_excludes, output_lines)
        elif os.path.isdir(path):
            process_folder(path, specs, all_excludes, output_lines)
        else:
            print(f"[Warning] Skipping invalid path: {path}", file=sys.stderr)

    output_text = "\n".join(output_lines)
    if args.output:
        try:
            with open(args.output, "w", encoding="utf-8") as f:
                f.write(output_text)
            print(f"[✓] Output written to {args.output}")
        except Exception as e:
            print(f"[Error] Failed to write output: {e}", file=sys.stderr)
    else:
        print(output_text)

if __name__ == "__main__":
    main()
