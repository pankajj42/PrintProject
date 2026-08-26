#!/usr/bin/env python3
import os
import sys
import argparse
from pathspec import PathSpec

# ---------------------- Default Exclusions ---------------------- #

# Common lockfiles, binaries, media, assets, and non-text formats
DEFAULT_EXCLUDES = {
    # Lockfiles
    "package-lock.json", 
    "yarn.lock", 
    "pnpm-lock.yaml", 
    "poetry.lock", 
    "Cargo.lock",
}

DEFAULT_EXCLUDE_EXTENSIONS = {
    # Images
    ".png", ".jpg", ".jpeg", ".gif", ".bmp", ".svg", ".webp", ".ico", ".tiff", ".psd", ".ai",
    # Audio & Video
    ".mp3", ".wav", ".ogg", ".flac", ".mp4", ".avi", ".mov", ".mkv", ".webm",
    # Documents & Archives
    ".pdf", ".zip", ".tar", ".gz", ".7z", ".rar", ".exe", ".dll", ".so", ".dylib",
    # Fonts
    ".ttf", ".otf", ".woff", ".woff2", ".eot",
    # Databases / Compiled / Binary
    ".db", ".sqlite", ".sqlite3", ".pyc", ".pyo", ".pyd", ".class"
}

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

def is_content_excluded(filepath: str, excludes: set[str]) -> bool:
    """Check if a file should be excluded based on DEFAULT_EXCLUDES, extensions, or CLI excludes."""
    filename = os.path.basename(filepath)
    _, ext = os.path.splitext(filename)

    # Explicit CLI excludes or default filename match
    if filename in excludes or filepath in excludes or filename in DEFAULT_EXCLUDES:
        return True

    # Exclude non-text/media/asset extensions by default
    if ext.lower() in DEFAULT_EXCLUDE_EXTENSIONS:
        return True

    return False

def collect_all_files(input_paths: list[str], specs: dict[str, PathSpec]):
    """Collect all non-hidden, non-gitignored files for tree listing and content generation."""
    collected_files = []

    for path in input_paths:
        if is_hidden(path) or is_ignored_by_gitignore(path, specs):
            continue

        if os.path.isfile(path):
            collected_files.append(path)
        elif os.path.isdir(path):
            for root, dirs, files in os.walk(path):
                # Filter out hidden directories in-place
                dirs[:] = [d for d in dirs if not d.startswith(".")]

                for name in files:
                    filepath = os.path.join(root, name)
                    if not is_hidden(filepath) and not is_ignored_by_gitignore(filepath, specs):
                        collected_files.append(filepath)
        else:
            print(f"[Warning] Skipping invalid path: {path}", file=sys.stderr)

    return sorted(list(set(collected_files)))

# ---------------------- File Operations ---------------------- #

def read_file(filepath: str):
    """Read file contents safely."""
    try:
        with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
            return f.read()
    except Exception as e:
        return f"[Error reading file: {e}]"

# ---------------------- Main Entry Point ---------------------- #

def main():
    parser = argparse.ArgumentParser(
        description="Print project structure and file contents into a single stream, respecting .gitignore and ignoring media/binary assets."
    )
    parser.add_argument("paths", nargs="+", help="Files or folders to include")
    parser.add_argument("--exclude", "-x", nargs="*", default=[], help="Files or folders to exclude explicitly from dumping contents")
    parser.add_argument("--output", "-o", help="Path to output file (default: print to stdout)")
    args = parser.parse_args()

    input_paths = [os.path.abspath(p) for p in args.paths]
    cli_excludes = {os.path.abspath(e) for e in args.exclude}.union({os.path.basename(e) for e in args.exclude})

    specs = collect_gitignore_specs(input_paths)
    all_files = collect_all_files(input_paths, specs)

    output_lines = []

    # --- Phase 1: Project Tree Listing ---
    output_lines.append("==========================================")
    output_lines.append("PROJECT FILE STRUCTURE")
    output_lines.append("==========================================")
    
    for filepath in all_files:
        rel_path = os.path.relpath(filepath, os.getcwd())
        if is_content_excluded(filepath, cli_excludes):
            output_lines.append(f"{rel_path} *")
        else:
            output_lines.append(f"{rel_path}")

    output_lines.append("\n* - excluded file - contents not printed below\n")

    # --- Phase 2: Dump File Contents ---
    output_lines.append("==========================================")
    output_lines.append("FILE CONTENTS")
    output_lines.append("==========================================")

    for filepath in all_files:
        if is_content_excluded(filepath, cli_excludes):
            continue
        
        rel_path = os.path.relpath(filepath, os.getcwd())
        output_lines.append(f"\n--- FILE: {rel_path} ---")
        output_lines.append(read_file(filepath))
        output_lines.append("--- END OF FILE ---")

    output_text = "\n".join(output_lines)

    # --- Output Handling ---
    if args.output:
        try:
            with open(args.output, "w", encoding="utf-8") as f:
                f.write(output_text)
            print(f"[✓] Output successfully written to {args.output}")
        except Exception as e:
            print(f"[Error] Failed to write output: {e}", file=sys.stderr)
    else:
        print(output_text)

if __name__ == "__main__":
    main()