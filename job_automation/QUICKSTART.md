# 🚀 QUICK START GUIDE

Get your job application bot running in 5 minutes!

## Step 1: Install (2 minutes)

```bash
cd job_automation
python setup.py
```

Wait for installation to complete.

## Step 2: Configure (2 minutes)

### A. Get OpenAI API Key
1. Go to: https://platform.openai.com/api-keys
2. Create new secret key
3. Copy the key

### B. Edit Config
Open `config.yaml` and paste your API key:

```yaml
openai_api_key: "sk-paste-your-key-here"
```

### C. Edit Profile
Open `profile/profile.json` and fill in:
- Your name, email, phone
- Your skills
- Your work experience
- Your education

**Minimum required fields:**
```json
{
  "personal_info": {
    "first_name": "John",
    "last_name": "Doe",
    "email": "john@email.com",
    "phone": "+1234567890"
  },
  "skills": {
    "programming_languages": ["Python", "Java"]
  },
  "job_portal_credentials": {
    "email": "john@email.com",
    "password": "YourPassword123"
  }
}
```

## Step 3: Run (1 minute)

```bash
python run.py
```

### What happens:
1. ✅ Browser opens
2. ✅ If not logged into LinkedIn, log in manually
3. ✅ Press Enter in terminal
4. ✅ Bot starts applying to jobs!

## 🎉 That's it!

The bot will:
- Search for jobs matching your profile
- Analyze each job with AI
- Generate tailored resumes
- Create custom cover letters
- Submit applications automatically
- Track everything in Excel

## 📊 Monitor Progress

- **Live logs**: Watch the terminal
- **Detailed logs**: `logs/automation.log`
- **Applications**: `data/applications.xlsx`
- **Resumes**: `resumes/` folder
- **Cover letters**: `cover_letters/` folder

## ⚙️ Common Adjustments

### Apply to more jobs
In `config.yaml`:
```yaml
max_applications_per_day: 100  # Increase from 50
min_match_score: 85  # Lower from 90
```

### Add more job titles
In `config.yaml`:
```yaml
target_roles:
  - "Software Developer"
  - "Backend Engineer"
  - "Full Stack Developer"
  # Add more...
```

### Change working hours
In `config.yaml`:
```yaml
working_hours:
  start: "08:00"  # Start earlier
  end: "20:00"    # Work longer
```

## 🆘 Need Help?

**Problem**: "Module not found"
**Solution**: Run `python setup.py` again

**Problem**: "OpenAI API key invalid"
**Solution**: Check your key in config.yaml

**Problem**: "Not logged into LinkedIn"
**Solution**: Log in manually when browser opens

**Problem**: Browser not opening
**Solution**: Run `python -m playwright install chromium`

## 📖 Full Documentation

See `README.md` for complete documentation.

## 💡 Pro Tips

1. ✅ Complete your profile.json fully
2. ✅ Start with small daily limits (20-30)
3. ✅ Monitor first few applications manually
4. ✅ Check generated resumes quality
5. ✅ Adjust match score threshold as needed

Happy job hunting! 🎯
