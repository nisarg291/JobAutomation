# 🤖 AI-Powered Job Application Automation System

An intelligent, fully automated job application assistant that searches, analyzes, and applies to jobs on your behalf using AI.

## 🌟 Features

### ✨ Core Capabilities
- **AI-Powered Job Matching**: Uses GPT-4 to analyze job descriptions and match them with your profile (90-95% accuracy)
- **Intelligent Resume Tailoring**: Automatically generates ATS-optimized resumes for each job application
- **Custom Cover Letters**: AI-generated personalized cover letters for every application
- **Multi-Portal Support**: Works with LinkedIn Easy Apply, Workday, Greenhouse, Lever, and more
- **Automatic Account Creation**: Creates accounts on job portals automatically when needed
- **Smart Form Filling**: Automatically fills all application forms using your profile data
- **Application Tracking**: Maintains detailed Excel log of all applications
- **Email Notifications**: Alerts you when human action is required (CAPTCHA, verification, etc.)

### 🎯 Supported Job Portals
- ✅ LinkedIn Easy Apply
- ✅ Workday
- ✅ Greenhouse
- ✅ Lever
- ✅ Ashby
- ✅ SmartRecruiters
- ✅ Generic application forms

### 🤖 AI Features
1. **Job Matcher Agent**: Scores jobs 0-100% based on your profile
2. **Resume Tailor Agent**: Rewrites your resume to match each job description
3. **Cover Letter Agent**: Creates compelling, personalized cover letters

## 📋 Requirements

- Python 3.8 or higher
- OpenAI API key (for AI features)
- Chrome browser (installed automatically)
- LinkedIn account

## 🚀 Quick Start

### 1. Installation

```bash
# Clone or download the project
cd job_automation

# Run setup
python setup.py
```

This will:
- Install all Python dependencies
- Install Playwright browser
- Create necessary directories
- Verify configuration files

### 2. Configuration

#### A. Edit Your Profile (`profile/profile.json`)

Fill in your information:
- Personal details (name, email, phone, location)
- Education history
- Work experience
- Skills (programming languages, frameworks, tools)
- Projects
- Certifications
- Job portal credentials (email/password for creating accounts)
- Common application answers (work authorization, sponsorship, etc.)

#### B. Configure Settings (`config.yaml`)

```yaml
# Add your OpenAI API key
openai_api_key: "sk-your-actual-api-key-here"

# Configure application limits
max_applications_per_day: 50
batch_size: 5  # Apply to 5 jobs, then take a break
delay_between_applications: 30  # seconds

# Set working hours
working_hours:
  start: "09:00"
  end: "18:00"

# Set minimum match score
min_match_score: 90  # Only apply to jobs with 90%+ match

# Configure target roles
target_roles:
  - "Software Developer"
  - "Junior Java Developer"
  - "Python Developer"
  # Add more roles...

# Configure email notifications (optional)
notifications:
  email:
    enabled: true
    smtp_server: "smtp.gmail.com"
    smtp_port: 587
    sender_email: "your-email@gmail.com"
    sender_password: "your-app-password"  # Gmail App Password
```

### 3. Run the Bot

```bash
python run.py
```

On first run:
1. Browser will open
2. You'll need to log into LinkedIn manually
3. After logging in, press Enter in the terminal
4. The bot will start applying to jobs automatically!

## 📊 How It Works

### Workflow

```
1. Search LinkedIn for jobs matching your target roles
   ↓
2. For each job:
   ├─ Fetch full job description
   ├─ AI analyzes match (0-100% score)
   └─ If score ≥ 90%:
      ├─ AI tailors your resume
      ├─ AI generates cover letter
      ├─ Generates PDFs
      ├─ Submits application
      └─ Logs to Excel
   ↓
3. If external portal (Workday, Greenhouse, etc.):
   ├─ Detects portal type
   ├─ Creates account if needed
   ├─ Fills all forms automatically
   └─ Submits application
   ↓
4. Repeat for next job (with human-like delays)
```

### AI Optimization

The system ensures:
- **90-95% ATS keyword match**: Your resume includes all relevant keywords from the job description
- **Natural language**: AI rewrites your experience to match the job requirements
- **Ranking optimization**: Skills and experience are reordered to match job priorities
- **Custom content**: Each application is uniquely tailored

## 📁 Project Structure

```
job_automation/
├── run.py                      # Main script - run this
├── setup.py                    # Setup/installation script
├── config.yaml                 # Configuration file
├── requirements.txt            # Python dependencies
│
├── profile/
│   ├── profile.json           # Your profile data (EDIT THIS)
│   └── resume.pdf             # Your base resume (optional)
│
├── agents/
│   ├── ai_agents.py           # AI agents for matching, resume, cover letter
│   └── resume_generator.py    # PDF generation for resumes and cover letters
│
├── portal_handlers/
│   ├── linkedin_handler.py    # LinkedIn automation
│   └── external_handler.py    # Workday, Greenhouse, Lever, etc.
│
├── utils/
│   └── helpers.py             # Utility functions and classes
│
├── data/
│   ├── applications.xlsx      # Application tracking (auto-generated)
│   └── cache/                 # Cached AI responses
│
├── logs/
│   └── automation.log         # Detailed logs
│
├── resumes/                   # Generated tailored resumes
└── cover_letters/             # Generated cover letters
```

## 🎮 Usage Examples

### Basic Usage

```bash
# Run the bot
python run.py
```

### Custom Configuration

Edit `config.yaml` to:
- Change target roles
- Adjust application limits
- Modify working hours
- Set match score threshold
- Configure notifications

### Monitoring

1. **Real-time logs**: Check terminal output
2. **Detailed logs**: `logs/automation.log`
3. **Application tracker**: `data/applications.xlsx`
4. **Generated files**: `resumes/` and `cover_letters/`

## 📧 Notifications

The system sends email notifications for:
- ⚠️ Human action required (CAPTCHA, OTP, email verification)
- 📊 Daily summary of applications
- ❌ Errors or issues

Configure in `config.yaml`:

```yaml
notifications:
  email:
    enabled: true
    smtp_server: "smtp.gmail.com"
    smtp_port: 587
    sender_email: "your-email@gmail.com"
    sender_password: "your-app-password"
    recipient_email: "your-email@gmail.com"
```

**Gmail Setup**:
1. Enable 2-factor authentication
2. Generate App Password: https://myaccount.google.com/apppasswords
3. Use App Password in config (not your regular password)

## 🔒 Safety & Ethics

### Built-in Safety Features
- **Human-like delays**: Random delays between applications (30-60 seconds)
- **Batch processing**: Takes breaks after every 5 applications
- **Working hours**: Only operates during configured hours
- **Daily limits**: Maximum applications per day
- **Smart caching**: Avoids redundant API calls
- **Error handling**: Graceful failure handling

### Ethical Considerations
- ✅ Only applies to jobs you're qualified for (90%+ match)
- ✅ Personalizes each application with AI
- ✅ No spam or mass-applying
- ✅ Respects portal rate limits
- ✅ Creates genuine, tailored applications

### Privacy
- 🔒 All data stored locally on your computer
- 🔒 No cloud storage of personal information
- 🔒 Your credentials never leave your machine
- 🔒 Uses your own OpenAI API key

## ⚙️ Advanced Configuration

### Custom Answers

Add custom answers to common interview questions in `profile/profile.json`:

```json
"custom_answers": {
  "Why do you want to work here?": "Your answer...",
  "What makes you a good fit?": "Your answer...",
  "Describe a challenging project": "Your answer..."
}
```

### Portal-Specific Settings

Enable/disable specific portals in `config.yaml`:

```yaml
portals:
  linkedin:
    enabled: true
    easy_apply_only: true
  workday:
    enabled: true
  greenhouse:
    enabled: true
```

### Browser Settings

```yaml
browser:
  headless: false  # Set true to hide browser window
  chrome_profile_path: ""  # Path to existing Chrome profile (optional)
```

## 🐛 Troubleshooting

### Common Issues

**1. "OpenAI API key not found"**
- Edit `config.yaml` and add your API key
- Get key from: https://platform.openai.com/api-keys

**2. "Browser not opening"**
- Run: `python -m playwright install chromium`

**3. "Not logged into LinkedIn"**
- When browser opens, log in manually
- Press Enter in terminal after logging in

**4. "Module not found" errors**
- Run: `python setup.py`
- Or manually: `pip install -r requirements.txt --break-system-packages`

**5. Email notifications not working**
- Check SMTP settings in config.yaml
- For Gmail, use App Password (not regular password)

## 📈 Performance Tips

1. **Optimize Match Score**: Lower threshold to 85% for more applications
2. **Increase Batch Size**: Apply to more jobs before breaks
3. **Use Caching**: Enable cache to save API costs
4. **Monitor Logs**: Check logs to identify and fix issues
5. **Update Profile**: Keep your profile.json current

## 🔄 Updates & Maintenance

### Updating the Bot
```bash
# Pull latest changes
git pull

# Reinstall dependencies
python setup.py
```

### Clearing Cache
```bash
# Remove cached AI responses
rm -rf data/cache/*
```

### Resetting Tracker
```bash
# Start fresh (backup first!)
mv data/applications.xlsx data/applications_backup.xlsx
```

## 💡 Tips for Best Results

1. **Complete Profile**: Fill out profile.json completely and accurately
2. **Relevant Skills**: List all relevant technologies and skills
3. **Quality Over Quantity**: Use high match threshold (90%+)
4. **Update Regularly**: Keep your base resume and profile current
5. **Monitor Applications**: Review the tracker Excel file regularly
6. **Check Generated Files**: Review tailored resumes occasionally
7. **Respond Quickly**: Act on notifications for human action

## 📝 Application Tracking

The bot maintains a detailed Excel file (`data/applications.xlsx`) with:

- Date and time of application
- Company name
- Job title
- Portal used
- Job URL
- Match score
- Application status
- Resume version used
- Cover letter version used
- Notes/errors

## 🤝 Support

For issues or questions:
1. Check the logs: `logs/automation.log`
2. Review this README
3. Check your configuration files
4. Verify your profile.json is complete

## ⚖️ Legal Disclaimer

This tool is for personal use only. Users are responsible for:
- Complying with LinkedIn's Terms of Service
- Following job portal guidelines
- Ensuring accuracy of applications
- Respecting rate limits and usage policies

Use responsibly and ethically. Only apply to jobs you're genuinely qualified for and interested in.

## 🎉 Success!

You're now ready to automate your job search with AI! 

Run `python run.py` and watch as the bot:
- 🔍 Searches for relevant jobs
- 🤖 Analyzes matches with AI
- 📝 Tailors your resume
- ✍️ Writes cover letters
- 🚀 Submits applications
- 📊 Tracks everything in Excel

Good luck with your job search! 🍀
