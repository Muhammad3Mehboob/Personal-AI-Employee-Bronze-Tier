"""
File System Watcher for AI Employee

Monitors a designated drop folder and creates action items when new files are detected.
This implements the file system watcher as described in the hackathon documentation.
"""

import time
import logging
from pathlib import Path
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
import shutil
from datetime import datetime
import os

class DropFolderHandler(FileSystemEventHandler):
    """Handles file system events and creates action items in the vault."""

    def __init__(self, vault_path: str):
        self.vault_path = Path(vault_path)
        self.needs_action = self.vault_path / 'Needs_Action'
        self.inbox = self.vault_path / 'Inbox'

        # Create directories if they don't exist
        self.needs_action.mkdir(parents=True, exist_ok=True)
        self.inbox.mkdir(parents=True, exist_ok=True)

        # Set up logging - use direct logger configuration (works even after basicConfig is called)
        log_dir = self.vault_path / 'Logs'
        log_dir.mkdir(parents=True, exist_ok=True)
        self.logger = logging.getLogger(self.__class__.__name__)
        self.logger.setLevel(logging.INFO)
        # Clear existing handlers to avoid duplicates
        self.logger.handlers = []
        fh = logging.FileHandler(log_dir / f'filesystem_watcher_{datetime.now().strftime("%Y%m%d")}.log')
        fh.setLevel(logging.INFO)
        fh.setFormatter(logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s'))
        self.logger.addHandler(fh)
        sh = logging.StreamHandler()
        sh.setLevel(logging.INFO)
        sh.setFormatter(logging.Formatter('%(message)s'))
        self.logger.addHandler(sh)

    def on_created(self, event):
        """Handle file creation events."""
        if event.is_directory:
            return

        source = Path(event.src_path)

        # Only process certain file types
        allowed_extensions = ['.txt', '.pdf', '.docx', '.xlsx', '.csv', '.md']

        # Check if the actual file extension is allowed
        if source.suffix.lower() in allowed_extensions:
            # This is a valid file with allowed extension, process it
            self.process_valid_file(source)
        else:
            # This might be a temporary file with a complex pattern like:
            # "file.txt.tmp.12345.67890" or "file.txt~" or "file.txt.swp"

            source_name = source.name

            # Remove common temporary suffix patterns like ".tmp.12345.67890"
            import re
            # Pattern matches: .tmp.NUMBERS or .tmp.NUMBERS.NUMBERS or similar temp patterns
            temp_pattern = r'\.[^.]*\.\d+(?:\.\d+)*$'

            # First, try removing complex temporary suffixes
            cleaned_name = re.sub(temp_pattern, '', source_name)

            # Check if the cleaned name has an allowed extension
            has_allowed_ext = False
            for ext in allowed_extensions:
                if cleaned_name.lower().endswith(ext):
                    has_allowed_ext = True
                    break

            if not has_allowed_ext:
                # Try another approach: check if any allowed extension appears anywhere in the name
                # before any temporary suffix
                temp_indicators = ['~', '.tmp', '.swp', '.bak', '.part', '.crdownload']

                # Look for allowed extensions in the original name
                for ext in allowed_extensions:
                    if ext in source_name.lower():
                        # Found an allowed extension somewhere in the name
                        # Check if it's followed by a temp indicator
                        pos = source_name.lower().rfind(ext)
                        if pos != -1:
                            # Check what comes after this extension
                            after_pos = pos + len(ext)
                            if after_pos < len(source_name):
                                remainder = source_name[after_pos:]
                                # If remainder contains only temp indicators, it's likely a temp file
                                is_temp = any(temp_indicator in remainder for temp_indicator in temp_indicators)
                                if is_temp:
                                    has_allowed_ext = True
                                    break
                            else:
                                # Extension is at the very end, but actual suffix is different
                                # This could be a complex temp file
                                has_allowed_ext = True
                                break

            if not has_allowed_ext:
                self.logger.info(f"Ignoring file {source.name}, extension not allowed")
                return

            # If it's likely a temp file for an allowed extension, wait briefly for it to be finalized
            time.sleep(0.5)

            # After waiting, check if the file still exists
            if not source.exists():
                return

            # Recheck the extension after the delay
            if source.suffix.lower() in allowed_extensions:
                # The file has the right extension now, process it
                self.process_valid_file(source)

    def process_valid_file(self, source: Path):
        """Process a file that has been validated as having an allowed extension."""
        # Create a copy in Inbox first
        inbox_dest = self.inbox / f'FILE_{source.name}'
        try:
            import shutil
            shutil.copy2(source, inbox_dest)
            self.logger.info(f"Copied {source.name} to Inbox")

            # Create metadata file with action item
            self.create_metadata(inbox_dest, source)

        except Exception as e:
            self.logger.error(f"Error processing file {source}: {str(e)}")

        # Create a copy in Inbox first
        inbox_dest = self.inbox / f'FILE_{source.name}'
        try:
            shutil.copy2(source, inbox_dest)
            self.logger.info(f"Copied {source.name} to Inbox")

            # Create metadata file with action item
            self.create_metadata(inbox_dest, source)

        except Exception as e:
            self.logger.error(f"Error processing file {source}: {str(e)}")

    def on_moved(self, event):
        """Handle file move/rename events (often occurs when temp files are finalized)."""
        if event.is_directory:
            return

        dest = Path(event.dest_path)

        # Only process certain file types
        allowed_extensions = ['.txt', '.pdf', '.docx', '.xlsx', '.csv', '.md']
        if dest.suffix.lower() in allowed_extensions:
            # This is a valid file with allowed extension, process it
            self.process_valid_file(dest)
        else:
            self.logger.info(f"Ignoring moved file {dest.name}, extension not allowed")

    def on_modified(self, event):
        """Handle file modification events."""
        if event.is_directory:
            return

        source = Path(event.src_path)

        # Only process certain file types
        allowed_extensions = ['.txt', '.pdf', '.docx', '.xlsx', '.csv', '.md']
        if source.suffix.lower() not in allowed_extensions:
            return

        # Create metadata file indicating modification
        self.create_modification_record(source)

    def create_metadata(self, inbox_file: Path, original_file: Path):
        """Create a metadata file in Needs_Action to trigger AI processing."""
        timestamp = datetime.now().isoformat()

        # Create action file in Needs_Action folder
        action_filename = f'ACTION_FILE_DROP_{inbox_file.stem}_{int(time.time())}.md'
        action_file = self.needs_action / action_filename

        # Determine urgency based on file type or content
        urgency = self.determine_urgency(original_file)

        content = f"""---
type: file_drop
original_name: {original_file.name}
size: {original_file.stat().st_size}
received: {timestamp}
priority: {urgency}
status: pending
---

# New File Dropped for Processing

## File Information
- **Original Name:** {original_file.name}
- **Size:** {original_file.stat().st_size} bytes
- **Type:** {original_file.suffix}
- **Location:** {original_file.parent}

## Suggested Actions
- [ ] Review file content
- [ ] Determine appropriate response
- [ ] Process according to Company Handbook rules
- [ ] Update Dashboard with status

## File Content Preview
```
{self.get_file_preview(original_file)}
```

## Next Steps
Move this file to appropriate folder after processing:
- /Done/ when completed
- /Plans/ if creating a plan
- /Pending_Approval/ if requires approval
"""

        action_file.write_text(content)
        self.logger.info(f"Created action item {action_filename}")

    def create_modification_record(self, modified_file: Path):
        """Create a record when an existing file is modified."""
        timestamp = datetime.now().isoformat()

        # Create action file in Needs_Action folder
        action_filename = f'ACTION_FILE_MOD_{modified_file.stem}_{int(time.time())}.md'
        action_file = self.needs_action / action_filename

        content = f"""---
type: file_modification
modified_file: {modified_file.name}
modified_time: {timestamp}
priority: low
status: pending
---

# File Modification Detected

## Modified File
- **Name:** {modified_file.name}
- **Path:** {modified_file}
- **Modified:** {timestamp}

## Action Required
- [ ] Review changes
- [ ] Determine if action needed
- [ ] Update relevant records if necessary
"""

        action_file.write_text(content)
        self.logger.info(f"Created modification record {action_filename}")

    def determine_urgency(self, file_path: Path):
        """Determine urgency level based on file characteristics."""
        # Check for urgent keywords in filename
        filename_lower = file_path.name.lower()
        urgent_keywords = ['urgent', 'asap', 'invoice', 'payment', 'billing', 'emergency']

        for keyword in urgent_keywords:
            if keyword in filename_lower:
                return 'high'

        # Check file type for importance
        if file_path.suffix.lower() in ['.pdf', '.xlsx', '.csv']:
            return 'medium'

        return 'low'

    def get_file_preview(self, file_path: Path, max_lines=10):
        """Get a preview of the file content."""
        try:
            if file_path.suffix.lower() == '.md':
                # For markdown files, read the content
                with open(file_path, 'r', encoding='utf-8') as f:
                    lines = f.readlines()
                    return ''.join(lines[:max_lines])
            elif file_path.suffix.lower() in ['.txt']:
                # For text files, read the content
                with open(file_path, 'r', encoding='utf-8') as f:
                    lines = f.readlines()
                    return ''.join(lines[:max_lines])
            else:
                # For other file types, just return the file name and size
                return f"[Binary file: {file_path.suffix} - {file_path.stat().st_size} bytes]"
        except Exception:
            return "[Could not read file content]"


def main():
    """Main function to start the file system watcher."""
    # Get vault path from environment variable or use default
    vault_path = os.getenv('VAULT_PATH', './AI_Employee_Vault')
    watch_folder = os.getenv('WATCH_FOLDER', './Watch_Folder')  # Folder to monitor

    # Create the watch folder if it doesn't exist
    Path(watch_folder).mkdir(parents=True, exist_ok=True)

    event_handler = DropFolderHandler(vault_path)
    observer = Observer()
    observer.schedule(event_handler, watch_folder, recursive=False)

    print(f"Starting file system watcher...")
    print(f"Monitoring: {watch_folder}")
    print(f"Vault path: {vault_path}")
    print("Press Ctrl+C to stop")

    observer.start()
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        observer.stop()
        print("\nStopping file system watcher...")

    observer.join()


if __name__ == "__main__":
    main()