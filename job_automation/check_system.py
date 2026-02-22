#!/usr/bin/env python3
"""
System Check Script
Verifies that everything is set up correctly
"""
import sys
import os
from pathlib import Path
import json
import yaml


def check_python_version():
    """Check Python version"""
    print("\n" + "="*60)
    print("🐍 Python Version Check")
    print("="*60)
    
    version = sys.version_info
    print(f"Python {version.major}.{version.minor}.{version.micro}")
    
    if version.major >= 3 and version.minor >= 8:
        print("✅ Python version OK")
        return True
    else:
        print("❌ Python 3.8 or higher required")
        return False


def check_dependencies():
    """Check if all dependencies are installed"""
    print("\n" + "="*60)
    print("📦 Dependencies Check")
    print("="*60)
    
    required = [
        'playwright',
        'openai',
        'pandas',
        'openpyxl',
        'yaml',
        'reportlab',
        'pdfplumber',
        'pypdf'
    ]
    
    all_ok = True
    
    for package in required:
        try:
            __import__(package)
            print(f"✅ {package}")
        except ImportError:
            print(f"❌ {package} - NOT INSTALLED")
            all_ok = False
    
    return all_ok


def check_config_file():
    """Check config.yaml"""
    print("\n" + "="*60)
    print("⚙️  Configuration File Check")
    print("="*60)
    
    if not Path('config.yaml').exists():
        print("❌ config.yaml not found")
        return False
    
    print("✅ config.yaml exists")
    
    try:
        with open('config.yaml', 'r') as f:
            config = yaml.safe_load(f)
        
        # Check API key
        api_key = config.get('openai_api_key', '')
        if api_key and api_key != 'your-openai-api-key-here':
            print("✅ OpenAI API key configured")
        else:
            print("⚠️  OpenAI API key not set")
            print("   → Edit config.yaml and add your API key")
        
        # Check other settings
        if config.get('target_roles'):
            print(f"✅ Target roles: {len(config['target_roles'])} configured")
        else:
            print("⚠️  No target roles configured")
        
        if config.get('working_hours'):
            print(f"✅ Working hours: {config['working_hours']['start']} - {config['working_hours']['end']}")
        
        return True
        
    except Exception as e:
        print(f"❌ Error reading config.yaml: {e}")
        return False


def check_profile_file():
    """Check profile.json"""
    print("\n" + "="*60)
    print("👤 Profile File Check")
    print("="*60)
    
    profile_path = Path('profile/profile.json')
    
    if not profile_path.exists():
        print("❌ profile/profile.json not found")
        return False
    
    print("✅ profile/profile.json exists")
    
    try:
        with open(profile_path, 'r') as f:
            profile = json.load(f)
        
        # Check essential fields
        personal_info = profile.get('personal_info', {})
        
        if personal_info.get('first_name') and personal_info.get('first_name') != 'Your First Name':
            print(f"✅ Name: {personal_info.get('first_name')} {personal_info.get('last_name')}")
        else:
            print("⚠️  Name not configured")
        
        if personal_info.get('email') and '@' in personal_info.get('email', ''):
            print(f"✅ Email: {personal_info['email']}")
        else:
            print("⚠️  Email not configured")
        
        if profile.get('skills'):
            total_skills = sum(len(skills) for skills in profile['skills'].values())
            print(f"✅ Skills: {total_skills} skills listed")
        else:
            print("⚠️  No skills configured")
        
        if profile.get('experience'):
            print(f"✅ Experience: {len(profile['experience'])} positions")
        else:
            print("⚠️  No experience configured")
        
        if profile.get('education'):
            print(f"✅ Education: {len(profile['education'])} entries")
        else:
            print("⚠️  No education configured")
        
        return True
        
    except Exception as e:
        print(f"❌ Error reading profile.json: {e}")
        return False


def check_directories():
    """Check required directories"""
    print("\n" + "="*60)
    print("📁 Directories Check")
    print("="*60)
    
    required_dirs = [
        'profile',
        'data',
        'data/cache',
        'logs',
        'resumes',
        'cover_letters'
    ]
    
    all_ok = True
    
    for directory in required_dirs:
        path = Path(directory)
        if path.exists():
            print(f"✅ {directory}/")
        else:
            print(f"❌ {directory}/ - NOT FOUND")
            all_ok = False
    
    return all_ok


def check_playwright():
    """Check Playwright browser"""
    print("\n" + "="*60)
    print("🌐 Playwright Browser Check")
    print("="*60)
    
    try:
        import subprocess
        result = subprocess.run(
            [sys.executable, '-m', 'playwright', '--version'],
            capture_output=True,
            text=True
        )
        
        if result.returncode == 0:
            print("✅ Playwright installed")
            print(f"   Version: {result.stdout.strip()}")
            return True
        else:
            print("❌ Playwright not working")
            return False
            
    except Exception as e:
        print(f"❌ Error checking Playwright: {e}")
        return False


def main():
    """Run all checks"""
    print("""
╔═══════════════════════════════════════════════════════════╗
║                                                           ║
║   🔍 JOB APPLICATION BOT - SYSTEM CHECK                  ║
║                                                           ║
╚═══════════════════════════════════════════════════════════╝
    """)
    
    checks = [
        ("Python Version", check_python_version),
        ("Dependencies", check_dependencies),
        ("Configuration", check_config_file),
        ("Profile", check_profile_file),
        ("Directories", check_directories),
        ("Playwright", check_playwright)
    ]
    
    results = []
    
    for name, check_func in checks:
        try:
            result = check_func()
            results.append((name, result))
        except Exception as e:
            print(f"❌ Error checking {name}: {e}")
            results.append((name, False))
    
    # Summary
    print("\n" + "="*60)
    print("📊 SUMMARY")
    print("="*60)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status} - {name}")
    
    print(f"\nTotal: {passed}/{total} checks passed")
    
    if passed == total:
        print("\n🎉 ALL CHECKS PASSED! You're ready to run the bot!")
        print("\nRun: python run.py")
    else:
        print("\n⚠️  Some checks failed. Please fix the issues above.")
        print("\nCommon fixes:")
        print("1. Run: python setup.py")
        print("2. Edit config.yaml and add your OpenAI API key")
        print("3. Edit profile/profile.json with your information")
        print("4. Run: python -m playwright install chromium")
    
    print()


if __name__ == '__main__':
    main()
