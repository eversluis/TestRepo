# Text File Reader CLI App - Roadmap

## Overview
Build a double-clickable bash script that reads a text file and displays its contents in the terminal. The app will pause after displaying content to keep the terminal window open.

## Features

### Core Functionality
- Double-clickable bash script
- File selection via argument or interactive prompt
- Display file contents with formatting
- Pause mechanism to keep terminal open
- Error handling for missing/unreadable files

## Issues

## Issue: Create Basic Text Reader Script

**Priority:** High
**Dependencies:** None

### Description
Create the core bash script that reads and displays text file contents. The script should accept a file path as an argument or prompt for one if not provided.

### Acceptance Criteria
- [ ] Script accepts file path as command line argument
- [ ] If no argument provided, prompts user for file path
- [ ] Reads and displays file contents
- [ ] Handles file not found errors gracefully
- [ ] Includes shebang for bash execution

### Technical Approach
- Use bash built-in commands (cat, read, echo)
- Implement error checking with file existence tests
- Add color output for better readability
- Structure code with functions for modularity

@claude

---

## Issue: Add Interactive File Browser

**Priority:** Medium
**Dependencies:** #1 (Basic Text Reader Script)

### Description
Enhance the script with an interactive file browser when no file is specified. Users can navigate directories and select files using arrow keys or numbers.

### Acceptance Criteria
- [ ] Display current directory contents
- [ ] Allow navigation into subdirectories
- [ ] Filter to show only text files (optional)
- [ ] Number-based selection system
- [ ] Return to parent directory option

### Technical Approach
- Use `ls` and `find` commands for file listing
- Implement menu system with `select` or manual loop
- Add file type detection using `file` command
- Color code directories vs files

@claude

---

## Issue: Make Script Double-Clickable

**Priority:** High
**Dependencies:** #1 (Basic Text Reader Script)

### Description
Configure the script to be double-clickable from file managers on different systems (Linux desktop environments, macOS).

### Acceptance Criteria
- [ ] Script opens in terminal when double-clicked
- [ ] Terminal stays open after execution
- [ ] Works on major Linux DEs (GNOME, KDE, XFCE)
- [ ] Works on macOS (if applicable)
- [ ] Includes installation instructions

### Technical Approach
- Add `.command` extension for macOS compatibility
- Make script executable with proper permissions
- Add "Press Enter to exit" prompt at end
- Create `.desktop` file for Linux desktop integration
- Document chmod +x requirements

@claude

---

## Issue: Add Text Formatting and Pagination

**Priority:** Medium
**Dependencies:** #1 (Basic Text Reader Script)

### Description
Implement text formatting features including line numbers, syntax highlighting (if applicable), and pagination for large files.

### Acceptance Criteria
- [ ] Option to show line numbers
- [ ] Pagination for files longer than terminal height
- [ ] Basic syntax highlighting for code files
- [ ] Word wrap option for long lines
- [ ] Display file info (size, lines, last modified)

### Technical Approach
- Use `less` or `more` for pagination
- Implement line numbering with `nl` or `cat -n`
- Detect terminal size with `tput`
- Add command line flags for options
- Use ANSI color codes for highlighting

@claude

---

## Issue: Create Installation Script and Documentation

**Priority:** Low
**Dependencies:** #1, #2, #3

### Description
Create an installation script that sets up the text reader for easy double-click access, along with comprehensive documentation.

### Acceptance Criteria
- [ ] Installation script for automatic setup
- [ ] README with usage instructions
- [ ] Examples of different use cases
- [ ] Troubleshooting section
- [ ] Uninstall instructions

### Technical Approach
- Bash installation script that handles permissions
- Creates desktop entries for Linux
- Sets up file associations (optional)
- Markdown documentation with screenshots
- Version checking and update mechanism

@claude

---

## Technical Stack
- **Language:** Bash
- **Dependencies:** Core Unix utilities (cat, less, etc.)
- **Packaging:** None (standalone script)
- **Platforms:** Linux, macOS, WSL

## Development Phases

### Phase 1: Core Functionality
- Basic text reader script
- Double-click configuration

### Phase 2: Enhanced Features  
- Interactive file browser
- Text formatting options

### Phase 3: Polish
- Installation automation
- Documentation