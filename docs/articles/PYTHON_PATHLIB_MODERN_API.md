# Python: pathlib Modern API — Copy, Move & Query Operations (3.13–3.14)

**Category**: ⭐ Best Practices
**Doc Type**: Python
**Tags**: Python, pathlib, Path, file operations, copy, move, 3.13, 3.14, stdlib, filesystem
**Date Added**: 2026-05-31

______________________________________________________________________

## Overview

Python 3.13 and 3.14 significantly expanded `pathlib.Path` with high-level file operations and new query/matching methods. Previously, operations like copying or moving files required `shutil`. Now `Path` objects can do these directly.

| Feature                 | Version | Summary                                |
| ----------------------- | ------- | -------------------------------------- |
| `Path.copy()`           | 3.14    | Copy file to destination               |
| `Path.copy_into()`      | 3.14    | Copy into a directory                  |
| `Path.move()`           | 3.14    | Move/rename file or directory          |
| `Path.move_into()`      | 3.14    | Move into a directory                  |
| `Path.info`             | 3.14    | Stat-like info without `stat()` call   |
| `PurePath.full_match()` | 3.12    | Glob pattern match against full path   |
| `Path.from_uri()`       | 3.13    | Create Path from `file://` URI         |
| `Path.recurse_symlinks` | 3.14    | Control symlink behavior in `rglob`    |
| `UnsupportedOperation`  | 3.14    | New exception for unsupported path ops |

______________________________________________________________________

## File Copy Operations (3.14)

### `Path.copy(target)` — copy file to exact destination

```python
from pathlib import Path

src = Path("config.json")
dst = Path("backup/config.json")

# Copy file — dst must include the filename
new_path = src.copy(dst)
# Returns the destination Path
```

Equivalent to `shutil.copy2(src, dst)` — preserves metadata.

```python
# Copy with overwrite
src.copy(dst)        # raises FileExistsError if dst exists (default)
src.copy(dst, follow_symlinks=False)   # copy symlink itself, not target
```

### `Path.copy_into(directory)` — copy into a directory (keep filename)

```python
src = Path("config.json")
backup_dir = Path("backup/")

# Copies to backup/config.json — preserves filename
src.copy_into(backup_dir)

# Equivalent to
src.copy(backup_dir / src.name)
```

### When to use which

| Operation                    | Method               | Example                                 |
| ---------------------------- | -------------------- | --------------------------------------- |
| Copy to exact path           | `src.copy(dst)`      | `f.copy(Path("archive/report_v2.pdf"))` |
| Copy into folder (keep name) | `src.copy_into(dir)` | `f.copy_into(Path("backup/"))`          |

______________________________________________________________________

## File Move Operations (3.14)

### `Path.move(target)` — move or rename

```python
src = Path("temp/data.csv")
dst = Path("data/processed.csv")

# Move file — can rename in the process
new_path = src.move(dst)

# Move directory
Path("old_dir").move(Path("new_dir"))
```

Equivalent to `shutil.move(src, dst)`.

```python
# Cross-device move (automatically copies + deletes)
Path("/tmp/file.txt").move(Path("/home/user/file.txt"))
```

### `Path.move_into(directory)` — move into a directory (keep filename)

```python
src = Path("upload/photo.jpg")
gallery = Path("photos/2026/")

# Moves to photos/2026/photo.jpg
src.move_into(gallery)
```

______________________________________________________________________

## `Path.info` — Fast File Metadata (3.14)

`Path.info` provides a lazy-cached view of file metadata without a full `stat()` round-trip:

```python
p = Path("data.csv")

info = p.info
info.exists()          # bool
info.is_file()         # bool
info.is_dir()          # bool
info.is_symlink()      # bool
info.size()            # int — file size in bytes
info.mtime()           # float — modification time (epoch)
info.ctime()           # float — creation/change time
```

`Path.info` is cached per instance — refreshed on next access after the path changes. Useful for checking multiple attributes without repeated syscalls:

```python
p = Path("output.log")
info = p.info

if info.exists() and info.size() > 0:
    process(p)
```

______________________________________________________________________

## `PurePath.full_match()` — Full-Path Glob Matching (3.12)

`Path.match()` only matches the rightmost parts of a path. `full_match()` matches the entire path:

```python
from pathlib import PurePath

p = PurePath("/home/user/docs/report.pdf")

# match() — matches from the right, ignores leading components
p.match("*.pdf")           # True
p.match("docs/*.pdf")      # True
p.match("/home/*.pdf")     # False — doesn't match full path

# full_match() — matches the entire path
p.full_match("*.pdf")                   # False — doesn't cover full path
p.full_match("**/*.pdf")               # True — ** covers any prefix
p.full_match("/home/user/docs/*.pdf")   # True
p.full_match("/home/**/*.pdf")          # True
```

### Filtering files by full path pattern

```python
from pathlib import Path

# Find all Python test files (not in venv or .git)
src = Path("project/")
test_files = [
    p for p in src.rglob("*.py")
    if p.full_match("**/test_*.py")
    and not p.full_match("**/venv/**")
    and not p.full_match("**/.git/**")
]
```

______________________________________________________________________

## `Path.from_uri()` — Create from `file://` URL (3.13)

```python
from pathlib import Path

# Create Path from file:// URI
p = Path.from_uri("file:///home/user/docs/report.pdf")
# Path('/home/user/docs/report.pdf')

p = Path.from_uri("file:///C:/Users/user/Desktop/file.txt")
# WindowsPath('C:/Users/user/Desktop/file.txt')

# URL encoding is decoded
p = Path.from_uri("file:///home/user/my%20documents/file.txt")
# Path('/home/user/my documents/file.txt')
```

The reverse (Path → URI) was already available via `Path.as_uri()`:

```python
Path("/home/user/report.pdf").as_uri()
# 'file:///home/user/report.pdf'
```

______________________________________________________________________

## `recurse_symlinks` in `rglob` (3.14)

Control whether `rglob`/`glob` follows symlinks when recursing:

```python
from pathlib import Path

p = Path("/data")

# Default — follows symlinks (can cause infinite loops)
list(p.rglob("*.py"))

# 3.14+ — don't follow symlinks
list(p.rglob("*.py", recurse_symlinks=False))

# Same for glob
list(p.glob("**/*.py", recurse_symlinks=False))
```

______________________________________________________________________

## `UnsupportedOperation` Exception (3.14)

New exception raised when a Path operation isn't supported on the current OS or path type:

```python
from pathlib import UnsupportedOperation

try:
    Path("/some/path").chown(uid=1000, gid=1000)
except UnsupportedOperation:
    print("chown not supported on this platform")
```

Previously these raised `NotImplementedError` — `UnsupportedOperation` is more specific and matches `io.UnsupportedOperation`.

______________________________________________________________________

## Migration: `shutil` vs `pathlib` (3.14+)

| Old (`shutil`)                          | New (`pathlib`)          |
| --------------------------------------- | ------------------------ |
| `shutil.copy2(src, dst)`                | `src.copy(dst)`          |
| `shutil.copy2(src, dst_dir / src.name)` | `src.copy_into(dst_dir)` |
| `shutil.move(src, dst)`                 | `src.move(dst)`          |
| `shutil.move(src, dst_dir / src.name)`  | `src.move_into(dst_dir)` |
| `os.stat(p).st_size`                    | `p.info.size()`          |
| `pathlib.Path(urlparse(uri).path)`      | `Path.from_uri(uri)`     |

`shutil` is still needed for `copytree`, `rmtree`, archive operations, and disk usage — `pathlib` doesn't cover everything.

______________________________________________________________________

## Key Rules

| Rule                                                         | Detail                                                                           |
| ------------------------------------------------------------ | -------------------------------------------------------------------------------- |
| Use `copy_into()` / `move_into()` to avoid manual name joins | `src.copy_into(dir)` is cleaner than `src.copy(dir / src.name)`                  |
| Use `full_match()` instead of `match()` for path patterns    | `match()` only checks right-hand components — misleading for full-path filtering |
| Use `recurse_symlinks=False` in untrusted directories        | Prevents infinite loops from circular symlinks                                   |
