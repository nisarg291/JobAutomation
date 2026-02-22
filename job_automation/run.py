#!/usr/bin/env python3
"""
Job Application Automation System
Main orchestrator script
"""
import sys
import os
from pathlib import Path
import time
import random
from datetime import datetime

# Add project root to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from utils.helpers import (
    Config, Profile, Logger, ApplicationTracker, 
    Notifier, Cache, human_delay, is_within_working_hours
)
from agents.ai_agents import JobMatcherAgent, ResumeTailorAgent, CoverLetterAgent
from agents.resume_generator import ResumeGenerator, CoverLetterGenerator
from portal_handlers.linkedin_handler import LinkedInHandler
from portal_handlers.external_handler import ExternalPortalHandler


class JobApplicationBot:
    """Main job application automation bot"""
    
    def __init__(self):
        # Initialize components
        self.config = Config('config.yaml')
        self.profile = Profile('profile/profile.json')
        self.logger = Logger('JobBot', 'logs/automation.log')
        self.tracker = ApplicationTracker('data/applications.xlsx')
        self.notifier = Notifier(self.config)
        self.cache = Cache('data/cache')
        
        # Initialize AI agents
        api_key = self.config.get('openai_api_key')
        model = self.config.get('model', 'gpt-4o-mini')
        
        if not api_key or api_key == 'your-openai-api-key-here':
            self.logger.error("❌ Please set your OpenAI API key in config.yaml")
            sys.exit(1)
        
        self.job_matcher = JobMatcherAgent(api_key, model, self.cache)
        self.resume_tailor = ResumeTailorAgent(api_key, model, self.cache)
        self.cover_letter_agent = CoverLetterAgent(api_key, model, self.cache)
        
        # Initialize generators
        self.resume_generator = ResumeGenerator('resumes')
        self.cover_letter_generator = CoverLetterGenerator('cover_letters')
        
        # Initialize LinkedIn handler
        self.linkedin_handler = None
        
        # Statistics
        self.stats = {
            'jobs_found': 0,
            'jobs_analyzed': 0,
            'jobs_matched': 0,
            'applications_submitted': 0,
            'applications_failed': 0
        }
    
    def run(self):
        """Main execution loop"""
        self.logger.info("=" * 60)
        self.logger.info("🤖 Job Application Automation Bot Started")
        self.logger.info("=" * 60)
        
        try:
            # Check working hours
            if not is_within_working_hours(self.config):
                self.logger.info("⏰ Outside working hours. Exiting.")
                return
            
            # Check daily limit
            applications_today = self.tracker.get_applications_today()
            max_daily = self.config.get('max_applications_per_day', 50)
            
            if applications_today >= max_daily:
                self.logger.info(f"✅ Daily limit reached ({applications_today}/{max_daily})")
                return
            
            # Initialize browser
            self.logger.info("🌐 Initializing browser...")
            self.linkedin_handler = LinkedInHandler(self.config, self.profile, self.logger)
            self.linkedin_handler.initialize_browser()
            
            # Check LinkedIn login status
            if not self.linkedin_handler.check_login_status():
                self.logger.warning("⚠️  Please log into LinkedIn manually in the browser")
                self.notifier.notify_human_action_required("Please log into LinkedIn")
                if not self.linkedin_handler.wait_for_manual_login():
                    self.logger.error("❌ LinkedIn login was not completed. Exiting.")
                    return
            
            # Main application loop
            self._application_loop()
            
        except KeyboardInterrupt:
            self.logger.info("\n⏹️  Bot stopped by user")
        except Exception as e:
            self.logger.error(f"❌ Error: {e}")
            self.notifier.send_email("❌ Bot Error", str(e))
        finally:
            # Cleanup
            if self.linkedin_handler:
                self.linkedin_handler.close_browser()
            
            # Send summary
            self._send_summary()
            
            self.logger.info("=" * 60)
            self.logger.info("🤖 Job Application Bot Stopped")
            self.logger.info("=" * 60)
    
    def _application_loop(self):
        """Main application loop"""
        target_roles = self.config.get('target_roles', [])
        target_locations = self.config.get('target_locations', [])
        batch_size = self.config.get('batch_size', 5)
        delay_between_apps = self.config.get('delay_between_applications', 30)
        delay_between_batches = self.config.get('delay_between_batches', 300)
        max_daily = self.config.get('max_applications_per_day', 50)
        
        applications_today = self.tracker.get_applications_today()
        
        for role in target_roles:
            if applications_today >= max_daily:
                break
            
            # Search for jobs
            for location in target_locations:
                if applications_today >= max_daily:
                    break
                
                self.logger.info(f"\n{'='*60}")
                self.logger.info(f"🔍 Searching: {role} in {location}")
                self.logger.info(f"{'='*60}")
                
                jobs = self.linkedin_handler.search_jobs(role, location)
                self.stats['jobs_found'] += len(jobs)
                
                batch_count = 0
                
                for job in jobs:
                    if applications_today >= max_daily:
                        break
                    
                    # Check if already applied
                    if self.tracker.is_already_applied(job['url']):
                        self.logger.info(f"⏭️  Already applied: {job['title']} at {job['company']}")
                        continue
                    
                    # Process job
                    result = self._process_job(job)
                    
                    if result['applied']:
                        applications_today += 1
                        batch_count += 1
                        
                        # Delay between applications
                        if applications_today < max_daily:
                            self.logger.info(f"⏳ Waiting {delay_between_apps}s before next application...")
                            time.sleep(delay_between_apps)
                        
                        # Batch delay
                        if batch_count >= batch_size and applications_today < max_daily:
                            self.logger.info(f"\n{'='*60}")
                            self.logger.info(f"☕ Batch complete. Taking a {delay_between_batches//60} minute break...")
                            self.logger.info(f"{'='*60}\n")
                            time.sleep(delay_between_batches)
                            batch_count = 0
    
    def _process_job(self, job):
        """Process a single job application"""
        job_title = job['title']
        company = job['company']
        job_url = job['url']
        
        self.logger.info(f"\n{'─'*60}")
        self.logger.info(f"📋 Processing: {job_title}")
        self.logger.info(f"🏢 Company: {company}")
        self.logger.info(f"{'─'*60}")
        
        try:
            # Get job description
            self.logger.info("📄 Fetching job description...")
            job_description = self.linkedin_handler.get_job_description(job_url)
            
            if not job_description:
                self.logger.warning("⚠️  Could not fetch job description")
                return {'applied': False}
            
            self.stats['jobs_analyzed'] += 1
            
            # AI: Analyze job match
            self.logger.info("🤖 Analyzing job match with AI...")
            match_result = self.job_matcher.analyze_job(job_description, self.profile.data)
            
            match_score = match_result.get('match_score', 0)
            decision = match_result.get('decision', 'SKIP')
            reasoning = match_result.get('reasoning', '')
            ats_keywords = match_result.get('ats_keywords', [])
            
            self.logger.info(f" Match Score: {match_score}%")
            self.logger.info(f"💡 Decision: {decision}")
            self.logger.info(f" Reasoning: {reasoning}")
            
            # Check threshold
            min_score = self.config.get('min_match_score', 90)
            
            if match_score < min_score or decision == 'SKIP':
                self.logger.info(f"⏭️  Skipping (score {match_score}% < {min_score}%)")
                self.tracker.add_application(
                    company, job_title, 'LinkedIn', job_url, 
                    match_score, 'Skipped', '', '', reasoning
                )
                return {'applied': False}
            
            self.stats['jobs_matched'] += 1
            
            # AI: Tailor resume
            self.logger.info(" Tailoring resume with AI...")
            tailored_content = self.resume_tailor.tailor_resume(
                job_description, self.profile.data, ats_keywords
            )
            
            # Generate resume PDF
            self.logger.info(" Generating resume PDF...")
            resume_path = self.resume_generator.generate_resume(
                self.profile.data, tailored_content, job_title
            )
            
            # AI: Generate cover letter
            self.logger.info(" Generating cover letter with AI...")
            cover_letter_text = self.cover_letter_agent.generate_cover_letter(
                job_description, company, job_title, self.profile.data
            )
            
            # Generate cover letter PDF
            self.logger.info(" Generating cover letter PDF...")
            cover_letter_path = self.cover_letter_generator.generate_cover_letter(
                cover_letter_text, self.profile.data, company, job_title
            )
            
            # Apply to job
            self.logger.info(" Submitting application...")
            
            if 'linkedin.com' in job_url:
                # LinkedIn Easy Apply
                apply_result = self.linkedin_handler.apply_to_job(
                    job_url, resume_path, cover_letter_path
                )
            else:
                # External portal
                external_handler = ExternalPortalHandler(
                    self.linkedin_handler.page, self.profile.data, self.logger
                )
                apply_result = external_handler.apply_to_external_job(
                    job_url, resume_path, cover_letter_path
                )
            
            # Track result
            if apply_result.get('success'):
                self.stats['applications_submitted'] += 1
                status = 'Applied'
                self.logger.info(f"✅ Successfully applied!")
                
                self.tracker.add_application(
                    company, job_title, job.get('portal', 'LinkedIn'), 
                    job_url, match_score, status,
                    Path(resume_path).name, Path(cover_letter_path).name,
                    'Successfully submitted'
                )
                
                return {'applied': True}
            else:
                self.stats['applications_failed'] += 1
                reason = apply_result.get('reason', 'Unknown error')
                self.logger.warning(f"  Application failed: {reason}")
                
                # Check if human action needed
                if apply_result.get('human_action_needed'):
                    self.notifier.notify_human_action_required(
                        f"Human action required for {job_title} at {company}\nReason: {reason}",
                        job_url
                    )
                
                self.tracker.add_application(
                    company, job_title, job.get('portal', 'LinkedIn'),
                    job_url, match_score, 'Failed',
                    Path(resume_path).name, Path(cover_letter_path).name,
                    reason
                )
                
                return {'applied': False}
        
        except Exception as e:
            self.logger.error(f" Error processing job: {e}")
            self.stats['applications_failed'] += 1
            return {'applied': False}
    
    def _send_summary(self):
        """Send daily summary"""
        self.logger.info("\n" + "=" * 60)
        self.logger.info("📊 SESSION SUMMARY")
        self.logger.info("=" * 60)
        self.logger.info(f"Jobs Found: {self.stats['jobs_found']}")
        self.logger.info(f"Jobs Analyzed: {self.stats['jobs_analyzed']}")
        self.logger.info(f"Jobs Matched (≥90%): {self.stats['jobs_matched']}")
        self.logger.info(f"✅ Applications Submitted: {self.stats['applications_submitted']}")
        self.logger.info(f"❌ Applications Failed: {self.stats['applications_failed']}")
        self.logger.info("=" * 60)
        
        # Send email summary
        self.notifier.notify_daily_summary(
            self.stats['applications_submitted'] + self.stats['applications_failed'],
            self.stats['applications_submitted'],
            self.stats['applications_failed']
        )


def main():
    """Entry point"""
    print("""
╔═══════════════════════════════════════════════════════════╗
║                                                           ║
║   🤖 JOB APPLICATION AUTOMATION BOT 🤖                   ║
║                                                           ║
║   AI-Powered Intelligent Job Application Assistant       ║
║                                                           ║
╚═══════════════════════════════════════════════════════════╝
    """)
    
    bot = JobApplicationBot()
    bot.run()


if __name__ == '__main__':
    main()
