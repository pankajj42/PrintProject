# Print Files Utility

A lightweight Python script designed to aggregate an entire codebase into a single formatted text file or console stream. This tool is built specifically to make sharing context-rich project codebases with AI agents easy, concise, and structured.

## Key Features

- **Project Tree Overview**: Generates an `ls -R` style manifest at the very top of the output, displaying all tracked project files.
- **Respects `.gitignore`**: Dynamically compiles `.gitignore` rules in real time to filter out untracked files and build directories.
- **Automated Asset Filtering**: Excludes binary media and non-text assets (images, video, audio, PDFs, archives, compiled binaries, fonts) from the content dump automatically.
- **Excluded File Indicators**: Files omitted by default rules or custom command-line options are marked with an asterisk (`*`) in the directory overview manifest.
- **Custom Exclusions**: Supports passing custom filenames or directory paths to skip at execution time.
- **Hidden File Protection**: Automatically ignores dotfiles and hidden folders (e.g., `.git`, `.env`, `.vscode`).

---

## Requirements

- **Python**: Version 3.10 or higher
- **Dependencies**: [`pathspec`](https://pypi.org/project/pathspec/)

Install missing dependencies via `pip`:
```bash
pip install pathspec
```

---

## Examples
1. Dump current directory to console:
   ```bash
   python print_files.py .
   ```
2. Dump directory into a output text file:

   ```bash
   python print_files.py . -o prompt_context.txt
   ```
3. Exclude specific folders or files dynamically:

   ```bash
   python print_files.py . -x test/ docs/ -o project_summary.txt
   ```