# AI Employee - Bronze Tier Implementation

This repository contains the Bronze Tier implementation of the Personal AI Employee as described in the hackathon documentation.

## Bronze Tier Features

✅ **Obsidian vault with Dashboard.md and Company_Handbook.md**
- Created complete dashboard with status tracking
- Created comprehensive company handbook with rules of engagement

✅ **One working Watcher script (File System Monitoring)**
- Implemented filesystem_watcher.py that monitors a designated folder
- Creates action items in /Needs_Action when new files are detected
- Supports various file types (.txt, .pdf, .docx, .xlsx, .csv, .md)

✅ **Claude Code successfully reading from and writing to the vault**
- Created test files to verify Claude can access the vault
- Implemented orchestrator to manage file processing

✅ **Basic folder structure: /Inbox, /Needs_Action, /Done**
- Created all required folders: Inbox, Needs_Action, Done, Plans, Pending_Approval, Logs, Briefings
- Implemented proper file organization system

✅ **AI functionality as Agent Skills**
- Created orchestrator.py to manage AI workflows
- Implemented approval workflow system

## Setup Instructions

1. **Install Dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Start the File System Watcher:**
   ```bash
   # Create a folder to watch
   mkdir Watch_Folder

   # Run the watcher
   python filesystem_watcher.py
   ```

3. **Start the Orchestrator:**
   ```bash
   python orchestrator.py
   ```

## Folder Structure
- `/Inbox` - Files that have been received
- `/Needs_Action` - Items requiring processing
- `/Done` - Completed items
- `/Plans` - Generated plans
- `/Pending_Approval` - Items awaiting human approval
- `/Logs` - System logs
- `/Briefings` - Generated reports

## Testing
To test the system:
1. Place a file in the Watch_Folder directory
2. The filesystem_watcher will detect it and create an action item in /Needs_Action
3. The orchestrator will process the action item and move it to /Done

## Architecture
The system follows the architecture described in the hackathon document:
- **Perception**: File system watcher monitors input
- **Reasoning**: Claude Code processes action items
- **Action**: Orchestrator manages workflows and approvals
- **Memory**: Obsidian vault stores all information

## Security
- All sensitive data stays local
- Human-in-the-loop for approvals
- Comprehensive logging for audit trail