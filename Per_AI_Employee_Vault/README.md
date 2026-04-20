# Personal AI Employee - Gold Tier Implementation

This repository contains the complete Gold Tier implementation of the Personal AI Employee as described in the hackathon documentation.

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

## Silver Tier Features

✅ **Two or more Watcher scripts (Gmail + WhatsApp + LinkedIn)**
- Gmail Watcher monitors for new emails
- WhatsApp Watcher monitors for new messages
- LinkedIn Poster for business updates

✅ **Automatically Post on LinkedIn about business to generate sales**

✅ **Claude reasoning loop that creates Plan.md files**

✅ **One working MCP server for external action (e.g., sending emails)**

✅ **Human-in-the-loop approval workflow for sensitive actions**

✅ **Basic scheduling via cron or Task Scheduler**

✅ **All AI functionality implemented as Agent Skills**

## Gold Tier Features

✅ **Full cross-domain integration (Personal + Business)**

✅ **Odoo accounting system integration**
- Self-hosted Odoo Community setup with Docker Compose
- MCP server for Odoo integration via JSON-RPC API
- Complete accounting functionality (customers, invoices, reports)

✅ **Facebook and Instagram integration**
- MCP server for Facebook/Instagram integration
- Automated posting capabilities
- Content generation from business updates
- Business summary reports

✅ **Instagram-specific features**
- Dedicated Instagram integration module
- Photo posts, carousels, and stories
- Instagram-specific analytics and insights
- Engaging caption generation

✅ **Twitter (X) integration**
- Dedicated Twitter/X integration module
- Tweet posting with media attachments
- Twitter-specific analytics and search capabilities
- Engaging tweet generation

✅ **Multiple MCP servers for different action types**
- Email MCP server
- Facebook MCP server
- Instagram MCP server
- Twitter MCP server
- Odoo MCP server

✅ **Weekly Business and Accounting Audit with CEO Briefing generation**

✅ **Error recovery and graceful degradation**

✅ **Comprehensive audit logging**

✅ **Ralph Wiggum loop for autonomous multi-step task completion**

✅ **Documentation of architecture and lessons learned**

## Setup Instructions

1. **Install Dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Set up Odoo with Docker:**
   ```bash
   cd docker
   docker-compose up -d
   ```

3. **Configure MCP servers in mcp_config.json**

4. **Set environment variables in .env file:**
   ```
   FACEBOOK_ACCESS_TOKEN=your_token
   FACEBOOK_APP_ID=your_app_id
   FACEBOOK_APP_SECRET=your_app_secret
   ODOO_URL=http://localhost:8069
   ODOO_DB=odoo_db
   ODOO_USERNAME=admin
   ODOO_PASSWORD=your_password
   ```

5. **Start the Orchestrator:**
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
- `/Facebook_Integration` - Facebook/Instagram integration modules
- `/Odoo_Integration` - Odoo ERP integration modules
- `/docker` - Docker Compose configuration

## Testing
To test the system:
1. Place a file in the Watch_Folder directory
2. The filesystem_watcher will detect it and create an action item in /Needs_Action
3. The orchestrator will process the action item and move it to /Done
4. For Facebook/Instagram tasks, create files with social media keywords
5. For accounting tasks, create files with financial/accounting keywords

## Architecture
The system follows the architecture described in the hackathon document with enhanced Gold tier integrations:
- **Perception**: Multiple watchers (Gmail, WhatsApp, LinkedIn, Facebook, Odoo)
- **Reasoning**: Claude Code processes action items with enhanced routing
- **Action**: Multiple MCP servers handle different integration types
- **Memory**: Obsidian vault stores all information
- **Orchestration**: Enhanced orchestrator with specialized routing

## Security

- **Encrypted credential vault** with AES-128-CBC encryption
- **Human-in-the-loop** for sensitive actions
- **Comprehensive audit logging** for all operations
- **Secure credential management** via encrypted vault (not plaintext .env)
- **Automatic expiry tracking** and rotation reminders
- **Emergency lockdown** capability for security incidents
- **`.gitignore`** prevents accidental credential commits

📚 **Security Documentation:**
- [**SECURITY_GUIDE.md**](SECURITY_GUIDE.md) - Complete security operations manual
- [**SECURITY_IMPLEMENTATION_SUMMARY.md**](SECURITY_IMPLEMENTATION_SUMMARY.md) - Quick reference
- [**TROUBLESHOOTING_GUIDE.md**](TROUBLESHOOTING_GUIDE.md) - Comprehensive problem solving

### Quick Security Setup

```bash
# 1. Migrate credentials to encrypted vault (one-time)
python secure_credentials_manager.py --vault ./AI_Employee_Vault --action status

# 2. Run security audit
python security_audit.py --audit --save-report

# 3. Check credential expiry
python security_audit.py --check-expiry
```

---

## Troubleshooting

### Common Issues & Quick Fixes

| Problem | Quick Fix |
|---------|----------|
| `ModuleNotFoundError` | `pip install -r requirements.txt` |
| Gmail not detecting emails | Delete `gmail_token.pickle` and re-authenticate |
| WhatsApp not working | Run `python whatsapp_watcher.py --visible` and scan QR |
| Odoo connection refused | `cd docker && docker-compose up -d` |
| Credentials not found | `python secure_credentials_manager.py --action get --key YOUR_KEY` |
| Ralph loop not completing | Check task files in `/Done` or increase `--max-iterations` |
| CEO briefing not generating | Run `python ceo_briefing_generator.py --vault ./AI_Employee_Vault` |

### Diagnostic Commands

```bash
# Full system health check
python -c "from orchestrator import AI_Employee_Orchestrator; print('✅ System OK')"

# Check all integrations
python -c "from credentials_helper import get_credentials_manager; print('✅ Credentials OK')"

# View recent errors
powershell "Get-Content AI_Employee_Vault\Logs\*.log -Tail 20 | Select-String 'ERROR'"

# Full security audit
python security_audit.py --audit
```

### Getting Help

For detailed troubleshooting with step-by-step solutions:

📖 **[TROUBLESHOOTING_GUIDE.md](TROUBLESHOOTING_GUIDE.md)** - Comprehensive guide covering:
- Startup issues
- Watcher problems (Gmail, WhatsApp, LinkedIn, Filesystem)
- Credential & security issues
- Social media integration errors
- Odoo/Accounting problems
- Ralph Wiggum loop troubleshooting
- CEO Briefing generator issues
- Performance & resource problems
- File system errors
- Network & API errors
- Diagnostic commands
- Recovery procedures

---

## Documentation Index

| Document | Purpose |
|----------|---------|
| [**README.md**](README.md) | This file - Project overview and setup |
| [**SECURITY_GUIDE.md**](SECURITY_GUIDE.md) | Security operations and credential management |
| [**SECURITY_IMPLEMENTATION_SUMMARY.md**](SECURITY_IMPLEMENTATION_SUMMARY.md) | Security architecture and quick reference |
| [**TROUBLESHOOTING_GUIDE.md**](TROUBLESHOOTING_GUIDE.md) | Comprehensive problem solving guide |
| [**RALPH_WIGGUM_AND_CEO_BRIEFING_IMPLEMENTATION.md**](RALPH_WIGGUM_AND_CEO_BRIEFING_IMPLEMENTATION.md) | New features implementation details |
| [**GOLD_TIER_IMPLEMENTATION_COMPLETE.md**](GOLD_TIER_IMPLEMENTATION_COMPLETE.md) | Gold tier completion checklist |
| [**Business_Goals.md**](Business_Goals.md) | Business objectives and targets |
| [**Company_Handbook.md**](Company_Handbook.md) | Rules of engagement and SOPs |

---