#!/usr/bin/env python3
"""
Setup script for Job Application Automation System
"""
import subprocess
import sys
import os
from pathlib import Path


def run_command(command, description):
    """Run a shell command and handle errors"""
    print(f"\n{'='*60}")
    print(f"📦 {description}")
    print(f"{'='*60}")
    
    try:
        result = subprocess.run(
            command,
            shell=True,
            check=True,
            capture_output=True,
            text=True
        )
        print(result.stdout)
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Error: {e}")
        print(e.stderr)
        return False


def main():
    print("""
╔═══════════════════════════════════════════════════════════╗
║                                                           ║
║   🛠️  JOB APPLICATION BOT - SETUP                        ║
║                                                           ║
╚═══════════════════════════════════════════════════════════╝
    """)
    
    # Check Python version
    if sys.version_info < (3, 8):
        print("❌ Python 3.8 or higher is required")
        sys.exit(1)
    
    print(f"✅ Python {sys.version_info.major}.{sys.version_info.minor} detected")
    
    # Install requirements
    if not run_command(
        f"{sys.executable} -m pip install --break-system-packages -r requirements.txt",
        "Installing Python dependencies"
    ):
        print("\n⚠️  Some packages failed to install. Trying alternative method...")
        run_command(
            f"{sys.executable} -m pip install -r requirements.txt",
            "Installing Python dependencies (alternative)"
        )
    
    # Install Playwright browsers
    if run_command(
        f"{sys.executable} -m playwright install chromium",
        "Installing Playwright Chromium browser"
    ):
        print("✅ Playwright browser installed")
    
    # Create necessary directories
    directories = [
        'profile',
        'data',
        'data/cache',
        'logs',
        'resumes',
        'cover_letters'
    ]
    
    print(f"\n{'='*60}")
    print("📁 Creating directories")
    print(f"{'='*60}")
    
    for directory in directories:
        Path(directory).mkdir(parents=True, exist_ok=True)
        print(f"✅ Created: {directory}/")
    
    # Check if config files exist
    print(f"\n{'='*60}")
    print("⚙️  Configuration Check")
    print(f"{'='*60}")
    
    if Path('config.yaml').exists():
        print("✅ config.yaml exists")
    else:
        print("⚠️  config.yaml not found - using template")
    
    if Path('profile/profile.json').exists():
        print("✅ profile/profile.json exists")
    else:
        print("⚠️  profile/profile.json not found - using template")
    
    # Success message
    print(f"\n{'='*60}")
    print("✅ SETUP COMPLETE!")
    print(f"{'='*60}")
    print("""
NEXT STEPS:

1. 📝 Edit your profile:
   - Open profile/profile.json
   - Fill in your personal information, skills, and experience

2. 🔑 Configure API keys:
   - Open config.yaml
   - Add your OpenAI API key (get from https://platform.openai.com/api-keys)
   - Configure email settings for notifications (optional)

3. 🌐 Browser Setup:
   - The bot will use a Chrome browser
   - On first run, you'll need to log into LinkedIn manually
   - The bot will remember your login session

4. ▶️  Run the bot:
   python run.py

5. 📊 Monitor progress:
   - Check logs/automation.log for detailed logs
   - Check data/applications.xlsx for application tracking
   - Check resumes/ and cover_letters/ for generated files

For help and documentation, see README.md
    """)


if __name__ == '__main__':
    main()
