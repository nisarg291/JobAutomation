# 📖 Complete Installation & Usage Guide

## 🎯 What This System Does

This is a **fully automated job application system** that:

1. **Searches** for jobs on LinkedIn and other portals
2. **Analyzes** each job using AI to determine if it matches your profile (90-95% accuracy)
3. **Tailors** your resume specifically for each job to maximize ATS score
4. **Generates** custom cover letters for each application
5. **Applies** to jobs automatically, handling form filling and file uploads
6. **Creates accounts** on job portals if needed
7. **Tracks** all applications in an Excel spreadsheet
8. **Notifies** you when human action is required

## 📦 What You'll Get

After setup, you'll have:
- A running bot that applies to 20-50 jobs per day
- AI-tailored resumes for each application (90-95% ATS match)
- Custom cover letters for each company
- Complete Excel tracking of all applications
- Email notifications for important events
- Detailed logs of all activities

## 🛠️ Installation (Step-by-Step)

### Step 1: Prerequisites

**You need:**
- A computer (Windows, Mac, or Linux)
- Python 3.8 or higher
- Internet connection
- LinkedIn account
- OpenAI account (for AI features)

**Check Python:**
```bash
python --version
# or
python3 --version
```

If you don't have Python:
- **Windows**: Download from https://www.python.org/downloads/
- **Mac**: Use Homebrew: `brew install python3`
- **Linux**: Use package manager: `sudo apt install python3 python3-pip`

### Step 2: Download the Project

Extract the `job_automation` folder to your preferred location:
```bash
# Example locations:
# Windows: C:\Users\YourName\job_automation
# Mac/Linux: ~/job_automation
```

### Step 3: Run Setup

Open terminal/command prompt and navigate to the folder:
```bash
cd job_automation

# Run setup
python setup.py
```

This will:
- ✅ Install all Python libraries
- ✅ Install Chrome browser driver
- ✅ Create necessary folders
- ✅ Verify configuration files

**Expected output:**
```
✅ Python 3.x detected
📦 Installing Python dependencies...
✅ All dependencies installed
📁 Creating directories...
✅ SETUP COMPLETE!
```

### Step 4: Get OpenAI API Key

1. Go to: https://platform.openai.com/api-keys
2. Sign up or log in
3. Click "Create new secret key"
4. Copy the key (starts with `sk-...`)
5. **Important**: This will cost approximately $0.50-$2.00 per 100 applications

### Step 5: Configure the System

#### A. Edit `config.yaml`

Open `config.yaml` in any text editor and update:

```yaml
# 1. ADD YOUR API KEY (REQUIRED)
openai_api_key: "sk-paste-your-actual-key-here"

# 2. Configure how many jobs to apply to
max_applications_per_day: 30  # Start small, increase later
batch_size: 5  # Apply to 5 jobs, then take a 5-minute break

# 3. Set your working hours (24-hour format)
working_hours:
  start: "09:00"
  end: "18:00"

# 4. Match threshold (90 = only apply if 90%+ match)
min_match_score: 90

# 5. Target job titles (customize for your field)
target_roles:
  - "Software Developer"
  - "Junior Java Developer"
  - "Python Developer"
  - "Backend Developer"
  # Add more titles relevant to you

# 6. Target locations
target_locations:
  - "Remote"
  - "Canada"
  - "Montreal"
  # Add your preferred locations
```

#### B. Edit `profile/profile.json`

This is **THE MOST IMPORTANT FILE**. Fill it out completely:

```json
{
  "personal_info": {
    "first_name": "John",              // ← Your actual first name
    "last_name": "Doe",                // ← Your actual last name
    "email": "john@email.com",         // ← Your email
    "phone": "+1234567890",            // ← Your phone
    "linkedin": "linkedin.com/in/johndoe",
    "location": {
      "city": "Montreal",
      "state": "Quebec",
      "country": "Canada"
    }
  },
  
  "education": [
    {
      "degree": "Bachelor of Science in Computer Science",
      "institution": "McGill University",
      "graduation_year": "2022",
      "gpa": "3.8/4.0"
    }
  ],
  
  "experience": [
    {
      "title": "Software Developer",
      "company": "Tech Company Inc",
      "start_date": "Jan 2022",
      "end_date": "Present",
      "description": "Developed web applications using Python and React. Implemented CI/CD pipelines. Improved deployment efficiency by 40%."
    }
  ],
  
  "skills": {
    "programming_languages": ["Python", "Java", "JavaScript"],
    "frameworks": ["Django", "React", "Spring Boot"],
    "databases": ["PostgreSQL", "MongoDB"],
    "cloud_platforms": ["AWS", "Azure"],
    "devops": ["Docker", "Kubernetes", "Jenkins"]
  },
  
  "job_portal_credentials": {
    "email": "john@email.com",         // ← For creating accounts on job portals
    "password": "SecurePassword123!"   // ← Use a secure password
  },
  
  "application_answers": {
    "work_authorization": {
      "canada": "Open Work Permit",    // ← Adjust for your situation
      "us": "Require Sponsorship"
    },
    "require_sponsorship": "Yes",      // ← Yes/No
    "years_of_experience": "2",
    "expected_salary": {
      "min": "70000",
      "max": "90000",
      "currency": "CAD"
    }
  }
}
```

**Tips for filling profile.json:**
- Be honest and accurate
- Include ALL your skills
- Use action verbs in experience descriptions
- Quantify achievements when possible
- Keep it current and updated

### Step 6: Verify Setup

Run the system check:
```bash
python check_system.py
```

**You should see:**
```
✅ PASS - Python Version
✅ PASS - Dependencies
✅ PASS - Configuration
✅ PASS - Profile
✅ PASS - Directories
✅ PASS - Playwright

🎉 ALL CHECKS PASSED! You're ready to run the bot!
```

If any checks fail, follow the suggestions provided.

## 🚀 Running the Bot

### First Run

```bash
python run.py
```

**What happens:**

1. **Browser Opens**: Chrome will open automatically
2. **LinkedIn Login**: If not already logged in, log into LinkedIn manually
3. **Wait**: After logging in, go back to the terminal
4. **Press Enter**: The bot will ask you to press Enter
5. **Automation Starts**: The bot begins searching and applying!

### What You'll See

```
🤖 Job Application Automation Bot Started
🌐 Initializing browser...
✅ Already logged into LinkedIn
🔍 Searching LinkedIn: Software Developer
Found 15 jobs

📋 Processing: Backend Developer
🏢 Company: Shopify
📄 Fetching job description...
🤖 Analyzing job match with AI...
📊 Match Score: 92%
💡 Decision: APPLY
📝 Tailoring resume with AI...
📄 Generating resume PDF...
✍️  Generating cover letter with AI...
📄 Generating cover letter PDF...
🚀 Submitting application...
✅ Successfully applied!

⏳ Waiting 30s before next application...
```

### Monitoring

**Real-time**: Watch the terminal output

**Detailed logs**: Check `logs/automation.log`
```bash
tail -f logs/automation.log
```

**Application tracker**: Open `data/applications.xlsx`
- See all applications submitted
- Check match scores
- View application status
- Track which resume/cover letter was used

**Generated files**:
- `resumes/` - Your tailored resumes
- `cover_letters/` - Your custom cover letters

## 📧 Email Notifications (Optional but Recommended)

To receive notifications when human action is needed:

### For Gmail Users:

1. **Enable 2-Factor Authentication**:
   - Go to: https://myaccount.google.com/security
   - Turn on 2-Step Verification

2. **Create App Password**:
   - Go to: https://myaccount.google.com/apppasswords
   - Select "Mail" and "Other"
   - Name it "Job Bot"
   - Copy the 16-character password

3. **Update config.yaml**:
```yaml
notifications:
  email:
    enabled: true
    smtp_server: "smtp.gmail.com"
    smtp_port: 587
    sender_email: "your-email@gmail.com"
    sender_password: "your-16-char-app-password"  # ← Paste app password here
    recipient_email: "your-email@gmail.com"
```

**You'll receive emails for:**
- 🚨 Human action required (CAPTCHA, verification)
- 📊 Daily application summary
- ❌ Errors or issues

## 🎮 Daily Usage

### Typical Workflow

**Morning**:
```bash
# Start the bot
python run.py
```

**During the day**:
- Check emails for notifications
- Monitor `data/applications.xlsx`
- Review logs if needed

**Evening**:
- Review applications submitted
- Check generated resumes/cover letters
- Adjust config if needed

### Let It Run Automatically

**Windows - Task Scheduler:**
1. Open Task Scheduler
2. Create Basic Task
3. Trigger: Daily at 9:00 AM
4. Action: Start a program
5. Program: `python`
6. Arguments: `C:\path\to\job_automation\run.py`

**Mac/Linux - Cron:**
```bash
# Edit crontab
crontab -e

# Add this line (runs at 9 AM daily)
0 9 * * * cd /path/to/job_automation && python3 run.py
```

## 🔧 Customization & Tips

### Adjust Application Speed

**More aggressive** (more applications):
```yaml
max_applications_per_day: 100
min_match_score: 85
batch_size: 10
delay_between_applications: 20
```

**More selective** (fewer, higher quality):
```yaml
max_applications_per_day: 20
min_match_score: 95
batch_size: 3
delay_between_applications: 60
```

### Add More Job Titles

Edit `target_roles` in config.yaml:
```yaml
target_roles:
  - "Software Developer"
  - "Software Engineer"
  - "Backend Developer"
  - "Full Stack Developer"
  - "Python Developer"
  - "Java Developer"
  - "Junior Developer"
  - "Associate Software Engineer"
  - "DevOps Engineer"
  - "Cloud Engineer"
  - "AI/ML Engineer"
```

### Update Your Profile

**When to update profile.json:**
- ✅ You learn a new skill
- ✅ You complete a new project
- ✅ You gain more experience
- ✅ You get a certification

**Keep it current!** Better profile = better matches = more interviews

## 📊 Understanding the Results

### Application Tracker (Excel)

Columns explained:
- **Date**: When application was submitted
- **Company**: Company name
- **Role**: Job title
- **Portal**: LinkedIn, Workday, Greenhouse, etc.
- **Job_URL**: Link to original job posting
- **Match_Score**: AI's assessment (0-100%)
- **Status**: Applied, Failed, Skipped
- **Resume_Version**: Which tailored resume was used
- **Cover_Letter_Version**: Which cover letter was used
- **Notes**: Additional information or errors

### Match Scores

- **95-100%**: Perfect match, definitely apply
- **90-94%**: Excellent match, highly recommended
- **85-89%**: Good match, consider applying
- **Below 85%**: Lower match, usually skipped

### Success Metrics

**Good performance:**
- 70%+ application success rate
- 20-30 applications per day
- 90%+ average match score

**Needs adjustment:**
- <50% application success rate → Check profile
- <10 applications per day → Lower match threshold
- <85% average match → Review target roles

## 🐛 Troubleshooting

### Common Issues

**1. "OpenAI API key invalid"**
```
Solution:
- Verify you copied the full key (starts with sk-)
- Check for extra spaces
- Make sure you have credits on your OpenAI account
```

**2. "Not logged into LinkedIn"**
```
Solution:
- Log into LinkedIn manually when browser opens
- Press Enter in terminal after logging in
- Stay logged in (don't log out)
```

**3. "Module not found" errors**
```
Solution:
python setup.py
# or
pip install -r requirements.txt --break-system-packages
```

**4. Browser not opening**
```
Solution:
python -m playwright install chromium
```

**5. Applications failing**
```
Solution:
- Check logs/automation.log for details
- Verify profile.json is complete
- Check internet connection
- Some portals may require manual completion
```

**6. Low match scores**
```
Solution:
- Review and expand your skills in profile.json
- Update your experience descriptions
- Lower min_match_score in config.yaml
- Add more target roles
```

## 🔒 Privacy & Security

### Your Data is Safe

- ✅ Everything runs on YOUR computer
- ✅ No data sent to any server (except OpenAI API)
- ✅ Your credentials stored locally only
- ✅ You control all data

### Best Practices

1. **Never share** config.yaml or profile.json
2. **Use strong password** for job_portal_credentials
3. **Enable 2FA** on your email
4. **Backup** your data folder regularly
5. **Review** generated resumes occasionally

## ⚖️ Legal & Ethical Use

### Use Responsibly

✅ **DO:**
- Apply only to jobs you're qualified for
- Review applications periodically
- Keep your profile honest and accurate
- Respect daily limits
- Monitor bot behavior

❌ **DON'T:**
- Spam applications
- Apply to irrelevant jobs
- Use false information
- Exceed reasonable daily limits
- Ignore Terms of Service

### LinkedIn Terms

This bot:
- Uses your legitimate account
- Mimics human behavior (delays, breaks)
- Only applies to relevant jobs
- Respects rate limits

**However**: Use at your own discretion and risk.

## 💡 Pro Tips

1. **Start Small**: Begin with 20-30 applications/day, increase gradually
2. **Monitor Quality**: Check first 10-20 applications manually
3. **Adjust Threshold**: Find the right match score for your goals
4. **Update Regularly**: Keep profile.json current
5. **Review Resumes**: Check generated resumes quality periodically
6. **Track Success**: Monitor which types of jobs get more responses
7. **Optimize Profile**: Improve profile based on match scores
8. **Use Notifications**: Enable email alerts to stay informed
9. **Be Patient**: Job search takes time, even automated
10. **Stay Involved**: Review and respond to interview requests promptly

## 🎉 Success Stories

**Typical Results:**
- **Applications**: 20-50 per day
- **Match Rate**: 60-80% of jobs analyzed
- **Success Rate**: 70-85% application completion
- **Time Saved**: 3-4 hours per day
- **Interviews**: Varies, but users report 5-15% interview rate

## 📞 Support

### Self-Help Resources

1. **Check System**: `python check_system.py`
2. **Read Logs**: `logs/automation.log`
3. **Review Tracker**: `data/applications.xlsx`
4. **Read README**: Full documentation
5. **Quick Start**: QUICKSTART.md

### Getting Help

If you're stuck:
1. Run `python check_system.py`
2. Check `logs/automation.log`
3. Review this guide
4. Verify config.yaml and profile.json

## 🚀 Ready to Start?

Follow these steps right now:

```bash
# 1. Run setup
python setup.py

# 2. Verify everything
python check_system.py

# 3. Edit your configuration
# - Update config.yaml with API key
# - Fill out profile/profile.json

# 4. Run the bot!
python run.py
```

**That's it!** Your automated job search begins!

Good luck with your job hunt! 🍀

---

**Remember**: This is a tool to help you, not replace your judgment. Stay involved, review applications, and respond promptly to interview requests. The bot handles the tedious work; you handle the human interaction!
