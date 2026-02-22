"""
Utility functions for the job automation system
"""
import json
import yaml
import logging
import pandas as pd
from datetime import datetime, timedelta
from pathlib import Path
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import hashlib
import time
import random


class Config:
    """Configuration manager"""
    
    def __init__(self, config_path='config.yaml'):
        self.config_path = Path(config_path)
        self.config = self.load_config()
    
    def load_config(self):
        """Load configuration from YAML file"""
        with open(self.config_path, 'r') as f:
            return yaml.safe_load(f)
    
    def get(self, key, default=None):
        """Get configuration value"""
        keys = key.split('.')
        value = self.config
        for k in keys:
            if isinstance(value, dict):
                value = value.get(k, default)
            else:
                return default
        return value


class Profile:
    """Profile data manager"""
    
    def __init__(self, profile_path='profile/profile.json'):
        self.profile_path = Path(profile_path)
        self.data = self.load_profile()
    
    def load_profile(self):
        """Load profile from JSON file"""
        with open(self.profile_path, 'r') as f:
            return json.load(f)
    
    def get(self, key, default=None):
        """Get profile value using dot notation"""
        keys = key.split('.')
        value = self.data
        for k in keys:
            if isinstance(value, dict):
                value = value.get(k, default)
            else:
                return default
        return value
    
    def get_all_skills(self):
        """Get all skills as a flat list"""
        skills = self.data.get('skills', {})
        all_skills = []
        for category, skill_list in skills.items():
            all_skills.extend(skill_list)
        return all_skills
    
    def get_full_name(self):
        """Get full name"""
        return f"{self.get('personal_info.first_name')} {self.get('personal_info.last_name')}"


class Logger:
    """Custom logger for the application"""
    
    def __init__(self, name='JobAutomation', log_file='logs/automation.log'):
        self.log_file = Path(log_file)
        self.log_file.parent.mkdir(parents=True, exist_ok=True)
        
        self.logger = logging.getLogger(name)
        self.logger.setLevel(logging.INFO)
        
        # File handler with UTF-8 encoding
        file_handler = logging.FileHandler(self.log_file, encoding='utf-8')
        file_handler.setLevel(logging.INFO)
        
        # Console handler with UTF-8 encoding
        console_handler = logging.StreamHandler()
        console_handler.setLevel(logging.INFO)
        # Set console stream to UTF-8
        import sys
        if sys.stdout.encoding != 'utf-8':
            import io
            sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
        
        # Formatter
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        file_handler.setFormatter(formatter)
        console_handler.setFormatter(formatter)
        
        self.logger.addHandler(file_handler)
        self.logger.addHandler(console_handler)
    
    def info(self, message):
        self.logger.info(message)
    
    def error(self, message):
        self.logger.error(message)
    
    def warning(self, message):
        self.logger.warning(message)
    
    def debug(self, message):
        self.logger.debug(message)


class ApplicationTracker:
    """Track job applications in Excel"""
    
    def __init__(self, excel_path='data/applications.xlsx'):
        self.excel_path = Path(excel_path)
        self.excel_path.parent.mkdir(parents=True, exist_ok=True)
        
        if self.excel_path.exists():
            self.df = pd.read_excel(self.excel_path)
        else:
            self.df = pd.DataFrame(columns=[
                'Date', 'Company', 'Role', 'Portal', 'Job_URL', 
                'Match_Score', 'Status', 'Resume_Version', 
                'Cover_Letter_Version', 'Notes'
            ])
            self.save()
    
    def add_application(self, company, role, portal, job_url, match_score, 
                       status, resume_version='', cover_letter_version='', notes=''):
        """Add a new application entry"""
        new_row = {
            'Date': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'Company': company,
            'Role': role,
            'Portal': portal,
            'Job_URL': job_url,
            'Match_Score': f"{match_score}%",
            'Status': status,
            'Resume_Version': resume_version,
            'Cover_Letter_Version': cover_letter_version,
            'Notes': notes
        }
        
        self.df = pd.concat([self.df, pd.DataFrame([new_row])], ignore_index=True)
        self.save()
    
    def is_already_applied(self, job_url):
        """Check if already applied to this job"""
        return job_url in self.df['Job_URL'].values
    
    def get_applications_today(self):
        """Get count of applications submitted today"""
        today = datetime.now().strftime('%Y-%m-%d')
        today_apps = self.df[self.df['Date'].str.contains(today, na=False)]
        return len(today_apps)
    
    def save(self):
        """Save DataFrame to Excel"""
        self.df.to_excel(self.excel_path, index=False, engine='openpyxl')


class Notifier:
    """Send email notifications"""
    
    def __init__(self, config):
        self.config = config
        self.enabled = config.get('notifications.email.enabled', False)
        self.smtp_server = config.get('notifications.email.smtp_server')
        self.smtp_port = config.get('notifications.email.smtp_port')
        self.sender_email = config.get('notifications.email.sender_email')
        self.sender_password = config.get('notifications.email.sender_password')
        self.recipient_email = config.get('notifications.email.recipient_email')
    
    def send_email(self, subject, body):
        """Send email notification"""
        if not self.enabled:
            return
        
        try:
            msg = MIMEMultipart()
            msg['From'] = self.sender_email
            msg['To'] = self.recipient_email
            msg['Subject'] = subject
            
            msg.attach(MIMEText(body, 'plain'))
            
            server = smtplib.SMTP(self.smtp_server, self.smtp_port)
            server.starttls()
            server.login(self.sender_email, self.sender_password)
            server.send_message(msg)
            server.quit()
            
            print(f"✉️  Email sent: {subject}")
        except Exception as e:
            print(f"❌ Failed to send email: {e}")
    
    def notify_human_action_required(self, message, job_url=''):
        """Notify that human action is required"""
        subject = "🚨 Job Application - Human Action Required"
        body = f"""
Job Application Automation Alert

{message}

Job URL: {job_url}

Please take action and the automation will continue.

Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
        """
        self.send_email(subject, body)
    
    def notify_daily_summary(self, applications_count, successes, failures):
        """Send daily summary"""
        subject = f"📊 Daily Job Application Summary - {applications_count} Applications"
        body = f"""
Daily Job Application Summary
Date: {datetime.now().strftime('%Y-%m-%d')}

Total Applications: {applications_count}
✅ Successful: {successes}
❌ Failed: {failures}

Check the Excel tracker for details.
        """
        self.send_email(subject, body)


class Cache:
    """Simple cache for job descriptions and AI responses"""
    
    def __init__(self, cache_dir='data/cache'):
        self.cache_dir = Path(cache_dir)
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        self.cache_duration_hours = 24
    
    def _get_cache_key(self, text):
        """Generate cache key from text"""
        return hashlib.md5(text.encode()).hexdigest()
    
    def get(self, key):
        """Get cached value"""
        cache_file = self.cache_dir / f"{self._get_cache_key(key)}.json"
        
        if cache_file.exists():
            with open(cache_file, 'r') as f:
                cache_data = json.load(f)
            
            # Check if cache is expired
            cached_time = datetime.fromisoformat(cache_data['timestamp'])
            if datetime.now() - cached_time < timedelta(hours=self.cache_duration_hours):
                return cache_data['value']
        
        return None
    
    def set(self, key, value):
        """Set cache value"""
        cache_file = self.cache_dir / f"{self._get_cache_key(key)}.json"
        
        cache_data = {
            'timestamp': datetime.now().isoformat(),
            'value': value
        }
        
        with open(cache_file, 'w') as f:
            json.dump(cache_data, f)


def human_delay(min_seconds=2, max_seconds=5):
    """Add human-like delay"""
    delay = random.uniform(min_seconds, max_seconds)
    time.sleep(delay)


def is_within_working_hours(config):
    """Check if current time is within working hours"""
    now = datetime.now()
    current_time = now.strftime('%H:%M')
    
    start_time = config.get('working_hours.start', '09:00')
    end_time = config.get('working_hours.end', '18:00')
    
    return start_time <= current_time <= end_time


def format_skills_for_resume(skills_dict):
    """Format skills dictionary for resume"""
    formatted = []
    for category, skills in skills_dict.items():
        category_name = category.replace('_', ' ').title()
        skills_str = ', '.join(skills)
        formatted.append(f"{category_name}: {skills_str}")
    return '\n'.join(formatted)


def extract_company_name(job_title_text):
    """Extract company name from job title text"""
    # This is a simple implementation, can be enhanced
    parts = job_title_text.split(' at ')
    if len(parts) > 1:
        return parts[-1].strip()
    
    parts = job_title_text.split(' - ')
    if len(parts) > 1:
        return parts[-1].strip()
    
    return "Unknown Company"
