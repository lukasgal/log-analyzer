# LogAnalyzer

Tkinter desktop tool for exploring large application logs. It parses logs using configurable regular expressions, groups entries, filters by time and severity, supports full‑text search, and offers thread‑centric views including a dependency graph.

## Screenshots

Main UI

![Main UI](doc/app-screenshot.png)

Thread dependency graph (deadlocks highlighted)

![Thread dependency graph](doc/screenshot-graph.jpg)

## Features

- Log parsing via named‑group regex patterns (configurable).
- Grouping by fields (e.g., `logType`, `className`, `threadName`, `description`).
- Time range filter, severity toggles (FATAL/ERROR/WARN/INFO/DEBUG/TRACE).
- Full‑text search with optional regex matching and inline highlighting.
- Tree/grid views with copy to clipboard (Ctrl+C) and jump to source line.
- Optional “Group by thread” mode and thread dump view.
- Thread dependency graph using `networkx` + `gravis` with deadlock highlighting.
- Drag and drop support (tkinterdnd2) when available.

## Configuration

The app requires a `config.cfg` next to the executable; if missing, startup fails (see `Config.py:load`).

Sections and expectations:

- `[GENERAL]`
  - `home_dir` – default directory for file dialogs; use `./` for project root.
- `[TREE]`
  - `group_by` – comma‑separated fields used as record key (subset of: `logType,className,threadName,description`). Example: `logType,className`.
- `[DATE_TIME_FORMAT]`
  - Map of pattern names → datetime format strings used by `datetime.strptime` for the `dateTime` field, e.g. `default = %Y-%m-%d %H:%M:%S,%f`.
- `[LOG_REGEXP]`
  - Map of pattern names → regex. The regex must define these named groups: `dateTime`, `logType`, `className`, `threadName`, `description`.
  - The keys here must exist in `[DATE_TIME_FORMAT]` with matching names.

Example `config.cfg`

```
[GENERAL]
home_dir = ./

[TREE]
group_by = logType,className

[DATE_TIME_FORMAT]
default = %Y-%m-%d %H:%M:%S,%f

[LOG_REGEXP]
# Example log4j-like line:
# 2024-10-12 16:35:41,123 [main] com.example.MyClass INFO - Started
default = ^(?P<dateTime>\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2},\d{3})\s+\[(?P<threadName>[^\]]+)\]\s+(?P<className>\S+)\s+(?P<logType>FATAL|ERROR|WARN|INFO|DEBUG|TRACE)\s+-\s+(?P<description>.*)$
```

## Installation

Requirements (Python 3.10+ recommended; tested with 3.11):

- `tkinter` (bundled with CPython on Windows/macOS; install `python3-tk` on some Linux distros)

Create a virtual environment and install deps (Windows PowerShell):

```
python -m venv venv
./venv/Scripts/Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

If `regex==2022.1.18` fails to build on Python 3.11 (MSVC missing), either install MSVC build tools or update/remove that pin (e.g., `regex>=2023.12`).

## Running

- Run the GUI: `python src/LogAnalyzer.py`
- Or use convenience scripts on Windows:
  - PowerShell: `./run.ps1`
  - CMD: `run.bat`
- Open files via the “Open…” button or drag and drop (if supported).

## Shortcuts

- `Ctrl+F` – focus search.
- `Ctrl+T` – show per‑thread popup.
- `Ctrl+D` – open thread dependency diagram.
- `Ctrl+C` – copy selected tree rows to clipboard.

## Thread Dependency Graph

Builds a directed graph of “thread waiting for thread” from the latest known state per thread; cycles are highlighted as deadlocks (see `ThreadDependencyViewer.py`). Requires `networkx` and `gravis`; the viewer renders an interactive HTML view.

## Packaging (optional)

PyInstaller example:

```
pyinstaller --onefile --windowed src/LogAnalyzer.py
```

If drag‑and‑drop fails in a frozen build, ensure `tkinterdnd2` resources are included (PyInstaller generally captures pure‑Python packages automatically).

Windows helper scripts:
- PowerShell: `./build-exe.ps1` (installs PyInstaller into venv if needed)
- CMD: `build-exe.bat`

## Project Structure (selected)

- `src/LogAnalyzer.py` - main GUI, filtering/search/grouping, glue code.
- `src/Parser.py` - file parsing using configured regex patterns and date formats.
- `src/Config.py` - loads `config.cfg` and provides accessors.
- `src/CustomTreeView.py`, `src/TreeDialog.py`, `src/Tooltip.py` - UI components.
- `src/ThreadDump.py`, `src/ThreadDependencyViewer.py` - thread views and dependency graph.
- `src/DateUtils.py` - timestamp helpers.
- `requirements.txt` - Python dependencies.

## Troubleshooting

- “Configuration file … doesn’t exist”: ensure `config.cfg` is in the working directory or pass/copy it next to the executable.
- Missing Tk: install OS package for Tk (Linux) or use official CPython builds.
- Drag‑and‑drop not working: verify `tkinterdnd2` installed and supported on OS; functionality gracefully degrades if not available.
- Build error for `regex` on Windows: install Visual C++ Build Tools or relax the version pin as noted above.
