<div align="center">

# 🧹 Ubuntu Cleaner

**A lightweight, conservative cleanup utility for Ubuntu and APT-based Linux systems.**

Inspect reclaimable cache space, review the plan, and clean only what you approve.

[![Platform](https://img.shields.io/badge/platform-Ubuntu%20%7C%20APT-E95420?logo=ubuntu&logoColor=white)](#-requirements)
[![Python](https://img.shields.io/badge/python-3.10%2B-3776AB?logo=python&logoColor=white)](#-requirements)
[![License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)

</div>

---

## ✨ Features

- **Dry-run by default** — scanning never deletes anything.
- **APT cache cleanup** — uses the package manager's own `apt-get clean` command.
- **Thumbnail cache cleanup** — removes the current user's regenerable thumbnail cache.
- **Old log cleanup** — finds regular `*.log` files older than a configurable age.
- **Explicit confirmation** — destructive actions require `--clean` and an additional confirmation unless `--yes` is supplied.
- **No shell command construction** — subprocess calls use argument lists instead of `shell=True`.
- **Clear results** — each cleanup operation reports success or failure, and failures produce a non-zero exit code.
- **No third-party Python dependencies** — uses the Python standard library.

## 📋 What gets inspected?

| Target | Default behavior | Notes |
|---|---|---|
| APT archive cache | Report size | Cleaned with `apt-get clean`; packages can be downloaded again when needed. |
| User thumbnails | Report size | Only the current user's `~/.cache/thumbnails` directory is targeted. |
| Old system logs | Report eligible files | Only regular `*.log` files older than 7 days are considered. |

> **Important:** This tool deliberately avoids broad deletion of temporary directories, browser profiles, application data, package databases, and files outside the listed locations. The reported reclaimable size is an estimate.

## 🚀 Requirements

- Ubuntu or another APT-based Linux distribution.
- Python 3.10 or newer.
- `sudo` access for system-level cleanup actions.

Check your Python version:

```bash
python3 --version
```

## 📦 Installation

Clone the repository:

```bash
git clone https://github.com/seyedsinanabavi/Ubuntu-cleaner.git
cd Ubuntu-cleaner
```

Make the launcher executable:

```bash
chmod +x run.sh
```

No `pip install` step is required.

## 🖥️ Usage

### 1. Scan only (recommended)

```bash
./run.sh
```

This is a read-only preview. It lists eligible cleanup targets and estimated sizes.

### 2. Review and clean interactively

```bash
./run.sh --clean
```

The program displays the scan report and asks you to type `yes` before making changes.

### 3. Clean without an interactive prompt

Use this only when running from a trusted script or automation:

```bash
./run.sh --clean --yes
```

`--yes` is accepted only together with `--clean`.

### 4. Change the minimum age for old logs

For example, inspect logs older than 30 days:

```bash
./run.sh --days 30
```

Clean logs older than 30 days:

```bash
./run.sh --clean --days 30
```

### 5. Run directly with Python

```bash
python3 cleaner.py
python3 cleaner.py --clean
```

## 🔐 Safety model

Ubuntu Cleaner is intentionally conservative:

1. **Preview first:** without `--clean`, no cleanup action is executed.
2. **Explicit opt-in:** `--clean` is required to delete anything.
3. **Confirmation:** interactive cleanup requires the exact response `yes`.
4. **Scoped targets:** only the locations documented above are considered.
5. **No shell interpolation:** external commands are invoked with argument arrays.
6. **Symlink-aware scanning:** symlinks are not followed when calculating directory sizes or selecting log files.
7. **Honest status:** failed operations are reported and cause a non-zero process exit status.

System cleanup may invoke `sudo`, which can ask for your password. Review the targets before approving cleanup. Keep backups of important data.

## 🧪 Tests

Run the test suite with the standard library:

```bash
python3 -m unittest discover -s tests -v
```

## 🛠️ Troubleshooting

**`sudo: a password is required`**

Run the command in an interactive terminal and enter your password when prompted.

**Some log files are not listed**

The current user may not have permission to inspect them. The scanner skips paths it cannot safely inspect.

**The reclaimed size differs from the estimate**

Files can change between scanning and cleanup. The displayed amount is an estimate, not a guarantee.

## 🤝 Contributing

Issues and pull requests are welcome.

1. Fork the repository.
2. Create a feature branch: `git switch -c feature/my-improvement`.
3. Add or update tests for behavior changes.
4. Run the test suite.
5. Open a pull request describing the change and its safety impact.

Please keep cleanup operations narrowly scoped and preserve dry-run behavior by default.

## 📄 License

This project is distributed under the MIT License. See [LICENSE](LICENSE).

---

<div align="center">

Made with ❤️ for a cleaner Ubuntu desktop.

</div>
