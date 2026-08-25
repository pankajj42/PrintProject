# Print Files Utility

This Python script is a utility tool designed to print or save the contents of specified files and folders to the console or a file. It intelligently respects `.gitignore` rules, excludes hidden files and directories, and allows for custom exclusions.

## Features

- **Respects .gitignore**: Automatically loads and applies `.gitignore` patterns from the current directory and subdirectories.
- **Excludes Hidden Files**: Skips files and directories that start with a dot (`.`).
- **Custom Exclusions**: Allows specifying additional files or folders to exclude.
- **Output Options**: Print to console or save to a file.
- **Recursive Folder Processing**: Processes all files in specified folders recursively.

## Requirements

- Python 3.x
- `pathspec` library (install via `pip install pathspec`)

## Usage

```bash
python print_files.py [paths] [--exclude exclusions] [--output file]
```

### Arguments

- `paths`: One or more files or folders to process. Required.
- `--exclude` or `-x`: Optional. List of files or folders to exclude explicitly. Can be filenames or full paths.
- `--output` or `-o`: Optional. Path to the output file. If not specified, output is printed to the console.

### Examples

1. **Print contents of a single file:**
   ```bash
   python print_files.py myfile.txt
   ```

2. **Print contents of all files in a folder:**
   ```bash
   python print_files.py myfolder/
   ```

3. **Print contents of multiple files and folders, excluding specific files:**
   ```bash
   python print_files.py file1.txt file2.txt myfolder/ --exclude temp.txt logs/
   ```

4. **Save output to a file:**
   ```bash
   python print_files.py myfolder/ --output output.txt
   ```

5. **Combine exclusions and output:**
   ```bash
   python print_files.py . --exclude node_modules/ .git/ --output project_contents.txt
   ```

## Output Format

The output lists each file's path, followed by its contents, separated by `--- END OF FILE ---` markers.

Example output:
```
path/to/file1.txt
Contents of file1.txt
--- END OF FILE ---

path/to/file2.txt
Contents of file2.txt
--- END OF FILE ---
```

## Notes

- The script uses UTF-8 encoding for reading files and handles errors gracefully.
- Hidden directories (starting with `.`) are skipped entirely during traversal.
- If a `.gitignore` file cannot be read, a warning is printed, but processing continues.
- Exclusions can be specified as exact filenames or full paths.