# cPanel Checker

A multi-threaded tool to check for cPanel accounts. This script allows you to quickly verify cPanel credentials with advanced features for security testing and validation.

## Features

- **Multi-threaded processing** for faster execution with configurable thread count
- **Automatic login verification** to cPanel accounts with domain enumeration
- **Domain Enumeration**: When checking cPanel credentials, the tool automatically fetches and counts domains associated with the account (including main domain, subdomains, and addon domains). The count represents unique domains discovered via the cPanel API (DomainInfo::domains_data), where subdomains and addon domains are counted separately from the main domain. This feature expands coverage for automatic login checks by identifying all domains hosted on the account. Users can disable domain enumeration by modifying the source code (the get_domain_count function). No external DNS lookups or subdomain brute-forcing is performed—only the domains registered in the cPanel account are enumerated.
- **Advanced input validation** with detailed error reporting for malformed entries
- **Progress tracking** with real-time statistics (processed/total)
- **Comprehensive error handling** with retry logic and timeout management
- **Pause and resume functionality** using `CTRL+C` for interruption control
- **Color-coded output** for better readability and status indication
- **Detailed statistics summary** at completion with success rates
- **Robust file parsing** that handles various input formats and skips invalid entries
- **Update checking capability** for keeping the tool current
- **Requirements.txt** for easy dependency management

---

## Prerequisites

- Python 3.6 or higher

## Installation

### CLI Version

For the command-line version, install basic dependencies:

```bash
pip install -r requirements.txt
```

Or manually:

```bash
pip install requests colorama termcolor
```

### GUI Version (Recommended)

For the full graphical interface with advanced features:

```bash
pip install -r requirements-gui.txt
```

Or manually:

```bash
pip install requests colorama termcolor customtkinter pillow matplotlib
```

### Quick Start

- **Windows**: Double-click `run-gui.bat`
- **Linux/Mac**: Run `./run-gui.sh` or `python cpanel-checker-gui.py`
- **CLI**: Run `python cpanel-checker.py --help`

---

## GUI Features (cPanel Checker GUI)

The GUI version offers a modern, hacker-style interface with tons of advanced features:

### 🎨 Modern Interface

- **Dark/Light Theme Support** - Switch between themes and color schemes
- **Responsive Design** - Adapts to different screen sizes
- **Tabbed Interface** - Organized sections for different functionalities
- **Real-time Updates** - Live progress and statistics

### 📊 Advanced Analytics

- **Live Progress Tracking** - Real-time progress bars and counters
- **Interactive Statistics Dashboard** - Visual cards showing success rates, totals, etc.
- **Recent Activity Feed** - Live feed of scanning activity
- **Performance Metrics** - Thread monitoring and timing statistics

### 🔍 Smart File Management

- **File Preview** - Analyze input files before scanning
- **Auto-generated Output** - Automatic timestamped output files
- **Format Validation** - Detects and reports malformed credential lines
- **Smart Parsing** - Handles various credential file formats

### ⚙️ Advanced Configuration

- **Thread Control** - Adjustable thread count (1-50)
- **Timeout Settings** - Configurable request timeouts
- **Retry Logic** - Customizable retry attempts and delays
- **Real-time Settings** - Apply configuration changes instantly

### 📋 Results Management

- **Advanced Filtering** - Filter by status, search by URL/username
- **Detailed Results Table** - Sortable columns with full details
- **Export Options** - Multiple export formats (JSON, CSV, HTML, TXT)
- **Export History** - Track all your exports

### 📝 Live Logging

- **Color-coded Logs** - Different colors for success, error, warning, info
- **Log Filtering** - Filter logs by severity level
- **Auto-scroll** - Automatically scroll to new messages
- **Log Export** - Save log sessions

### 🎯 Control Features

- **One-click Start/Stop** - Simple controls for scanning operations
- **Pause/Resume** - Interrupt and continue scanning anytime
- **Keyboard Shortcuts** - F5 (Start), F6 (Pause), F7 (Stop), Ctrl+O (Open), Ctrl+S (Save)
- **Status Indicators** - Clear status messages and progress indicators

---

## Usage

### Command-Line Arguments

| Argument           | Description                                   | Required/Default          |
|--------------------|-----------------------------------------------|---------------------------|
| `--file`           | Input file containing cPanel credentials (Format: `url|username|password`). | **Required**              |
| `-o`               | Output file to save successful logins.        | Default: `<file>_success.txt` |
| `--threads`        | Number of threads to use for processing.      | Default: `10`             |
| `--check-updates`  | Check for script updates and exit.            | Optional                  |

### Input File Format

The input file should contain cPanel login details in the following format:

```
http://example.com:2082|username|password
https://secure.example.com:2083|admin|password123
```

### GUI Usage

1. **Launch the GUI**: Run `python cpanel-checker-gui.py` or use the provided scripts
2. **Load Input File**: Click "Browse" to select your credential file
3. **Preview File**: Check file statistics before scanning
4. **Configure Settings**: Adjust threads, timeouts, and other options
5. **Start Scanning**: Click the start button and monitor progress
6. **View Results**: Browse results in the dedicated tab
7. **Export Data**: Export results in various formats

### CLI Usage

To use the command-line version:

```bash
python cpanel-checker.py --file cpanel.txt -o results.txt --threads 20
```

- Replace `cpanel.txt` with your input file containing credentials.
- Use the `-o` flag to specify an output file. Default is `<input_file>_success.txt`.
- Adjust the `--threads` parameter to control concurrency.

### Pausing and Resuming

Press `CTRL+C` during execution to pause the script. You will be prompted to:

- Enter `e` to exit.
- Enter `r` to resume.

### Example Output

```
Warning: Line 15 has invalid format (expected url|username|password): malformed|line
Warning: Skipped 3 malformed lines in input file.

   _____           _             _____ _               _
  / ____|         | |           / ____| |             | |
 | |    _   _ _ __ | | ____ _ _ _| |    | |__   ___  ___| | _____ _ __
 ...
cPanel Checker Version: 1.0
Starting cPanel checker with 562 credentials using 10 threads...
Results will be saved to: results.txt

[SUCCESS] 45/562 --> https://example.com:2083 | Domains: 3
[FAILED] 46/562 --> https://bad.example.com:2083 | Error: HTTP 401

============================================================
SCANNING COMPLETE
============================================================
Successful logins: 45
Failed logins: 517
Total processed: 562
Success rate: 8.0%
Results saved to: results.txt
============================================================
```

---

## Configuration

The tool includes several configurable constants that can be modified in the source code:

- `REQUEST_TIMEOUT`: HTTP request timeout in seconds (default: 30)
- `MAX_RETRIES`: Maximum number of retry attempts for failed requests (default: 2)
- `RETRY_DELAY`: Delay between retry attempts in seconds (default: 1)

---

## Security Considerations

**⚠️ SSL Warning Suppression**: This tool suppresses SSL certificate warnings to allow testing of servers with self-signed certificates. This is necessary for testing cPanel installations that use self-signed SSL certificates.

**Security Implications**:
- SSL verification is disabled (`verify=False`) for HTTPS requests
- This tool should only be used in trusted environments
- Do not use on public networks or with credentials you don't own

**Recommended Mitigations**:
- Use only in isolated/trusted environments (e.g., local networks, dedicated test servers)
- If possible, add the target hosts to a trusted hosts list in your environment
- For production use, consider modifying the code to enable SSL verification by setting `verify=True` and adding trusted certificates
- To disable SSL suppression entirely, change `verify=False` to `verify=True` in the source code (requests calls in cpanel-checker.py and cpanel-checker-gui.py)

## Notes

- This tool suppresses SSL warnings for secure URLs to handle self-signed certificates.
- Input validation automatically skips malformed lines and provides detailed warnings.
- The tool includes retry logic for transient network errors.
- Progress is displayed in real-time with current statistics.
- All successful logins are saved to the output file in the same format as input.

---
