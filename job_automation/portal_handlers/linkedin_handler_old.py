"""
LinkedIn Job Portal Handler
Handles job search and Easy Apply automation on LinkedIn
"""
from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeout
import time
import random
from pathlib import Path


class LinkedInHandler:
    """Handle LinkedIn job applications"""
    
    def __init__(self, config, profile, logger):
        self.config = config
        self.profile = profile
        self.logger = logger
        self.page = None
        self.browser = None
        self.context = None
    
    def initialize_browser(self):
        """Initialize Playwright browser"""
        self.playwright = sync_playwright().start()
        
        headless = self.config.get('browser.headless', False)
        
        # Always try to connect to existing Chrome or use user data directory
        try:
            # Try to use default Chrome user data directory
            import os
            user_home = os.path.expanduser("~")
            
            # Windows default Chrome profile
            chrome_profile = os.path.join(user_home, 'AppData', 'Local', 'Google', 'Chrome', 'User Data')
            
            # Check if path exists
            if os.path.exists(chrome_profile):
                self.logger.info(f"🌐 Using Chrome profile: {chrome_profile}")
                self.browser = self.playwright.chromium.launch_persistent_context(
                    user_data_dir=chrome_profile,
                    headless=headless,
                    channel='chrome',  # Use installed Chrome
                    args=['--start-maximized', '--disable-blink-features=AutomationControlled'],
                    viewport={'width': 1920, 'height': 1080}
                )
                self.page = self.browser.pages[0] if self.browser.pages else self.browser.new_page()
            else:
                # Fallback to regular browser
                self.logger.info("🌐 Using regular Chrome browser")
                self.browser = self.playwright.chromium.launch(
                    headless=headless,
                    channel='chrome',
                    args=['--start-maximized', '--disable-blink-features=AutomationControlled']
                )
                self.context = self.browser.new_context(viewport={'width': 1920, 'height': 1080})
                self.page = self.context.new_page()
        except Exception as e:
            self.logger.warning(f"⚠️  Could not use Chrome profile: {e}")
            self.logger.info("🌐 Using regular browser")
            self.browser = self.playwright.chromium.launch(headless=headless)
            self.context = self.browser.new_context(viewport={'width': 1920, 'height': 1080})
            self.page = self.context.new_page()
        
        self.logger.info("✅ Browser initialized")
    
    def close_browser(self):
        """Close browser"""
        if self.browser:
            self.browser.close()
        if self.playwright:
            self.playwright.stop()
        self.logger.info("Browser closed")
    
    def check_login_status(self):
        """Check if already logged into LinkedIn"""
        try:
            self.page.goto('https://www.linkedin.com/feed/', wait_until='domcontentloaded')
            time.sleep(3)
            
            # Check if we're on the feed (logged in) or login page
            if 'feed' in self.page.url or 'mynetwork' in self.page.url:
                self.logger.info("✅ Already logged into LinkedIn")
                return True
            else:
                self.logger.warning("⚠️  Not logged into LinkedIn. Please log in manually.")
                return False
        except Exception as e:
            self.logger.error(f"Error checking login status: {e}")
            return False
    
    def search_jobs(self, keywords, location=''):
        """Search for jobs on LinkedIn"""
        try:
            # Build LinkedIn jobs search URL
            search_url = "https://www.linkedin.com/jobs/search/?"
            
            # Add keywords
            search_url += f"keywords={keywords.replace(' ', '%20')}"
            
            # Add location
            if location:
                search_url += f"&location={location.replace(' ', '%20')}"
            
            # Add filters for better results
            search_url += "&f_TPR=r86400"  # Posted in last 24 hours
            
            # Add Easy Apply filter if enabled
            if self.config.get('portals.linkedin.easy_apply_only', True):
                search_url += "&f_AL=true"
            
            self.logger.info(f"🔍 Searching LinkedIn: {keywords} in {location}")
            self.logger.info(f"📍 URL: {search_url}")
            
            self.page.goto(search_url, wait_until='domcontentloaded', timeout=30000)
            time.sleep(random.uniform(4, 6))
            
            # Wait for job listings to load
            try:
                self.page.wait_for_selector('.jobs-search-results__list', timeout=10000)
            except:
                self.logger.warning("⚠️  Job list not found, trying alternative selectors...")
            
            # Get job cards with multiple selectors
            jobs = []
            
            # Try multiple selectors for job cards
            job_selectors = [
                '.jobs-search-results__list-item',
                '.job-card-container',
                '.scaffold-layout__list-item',
                '[data-job-id]'
            ]
            
            job_cards = []
            for selector in job_selectors:
                job_cards = self.page.query_selector_all(selector)
                if job_cards:
                    self.logger.info(f"✅ Found {len(job_cards)} jobs using selector: {selector}")
                    break
            
            if not job_cards:
                self.logger.warning("⚠️  No job cards found")
                return []
            
            # Extract job information
            for idx, card in enumerate(job_cards[:30]):  # Limit to first 30
                try:
                    # Click on the card to load details
                    card.click()
                    time.sleep(random.uniform(1, 2))
                    
                    # Try multiple selectors for job title
                    title_selectors = [
                        '.job-card-list__title',
                        '.jobs-unified-top-card__job-title',
                        'h1.t-24',
                        '.job-details-jobs-unified-top-card__job-title',
                        'a.job-card-container__link'
                    ]
                    
                    job_title = None
                    for selector in title_selectors:
                        elem = card.query_selector(selector) or self.page.query_selector(selector)
                        if elem:
                            job_title = elem.inner_text().strip()
                            break
                    
                    # Try multiple selectors for company
                    company_selectors = [
                        '.job-card-container__primary-description',
                        '.jobs-unified-top-card__company-name',
                        '.job-details-jobs-unified-top-card__company-name',
                        'a.job-card-container__company-name'
                    ]
                    
                    company = None
                    for selector in company_selectors:
                        elem = card.query_selector(selector) or self.page.query_selector(selector)
                        if elem:
                            company = elem.inner_text().strip()
                            break
                    
                    # Get job ID from data attribute or URL
                    job_id = card.get_attribute('data-job-id')
                    if not job_id:
                        # Try to get from link
                        link_elem = card.query_selector('a') or self.page.query_selector('.jobs-details__main-content a')
                        if link_elem:
                            href = link_elem.get_attribute('href')
                            if href and 'currentJobId=' in href:
                                job_id = href.split('currentJobId=')[1].split('&')[0]
                    
                    # Construct job URL
                    if job_id:
                        job_url = f"https://www.linkedin.com/jobs/view/{job_id}"
                    else:
                        job_url = self.page.url
                    
                    if job_title and company:
                        self.logger.info(f"  {idx+1}. {job_title} at {company}")
                        
                        jobs.append({
                            'title': job_title,
                            'company': company,
                            'url': job_url,
                            'easy_apply': True,  # Filtered by Easy Apply
                            'portal': 'LinkedIn'
                        })
                    
                except Exception as e:
                    self.logger.warning(f"⚠️  Error extracting job {idx+1}: {e}")
                    continue
            
            self.logger.info(f"✅ Found {len(jobs)} jobs")
            return jobs
            
        except Exception as e:
            self.logger.error(f"❌ Error searching jobs: {e}")
            return []
    
    def get_job_description(self, job_url):
        """Get full job description"""
        try:
            self.page.goto(job_url, wait_until='domcontentloaded')
            time.sleep(random.uniform(2, 4))
            
            # Try different selectors for job description
            description = ''
            selectors = [
                '.jobs-description__content',
                '.jobs-description',
                '.description__text',
                '#job-details'
            ]
            
            for selector in selectors:
                elem = self.page.query_selector(selector)
                if elem:
                    description = elem.inner_text()
                    break
            
            return description
            
        except Exception as e:
            self.logger.error(f"Error getting job description: {e}")
            return ""
    
    def apply_to_job(self, job_url, resume_path='', cover_letter_path=''):
        """Apply to job using Easy Apply"""
        try:
            self.logger.info(f"📝 Applying to job: {job_url}")
            self.page.goto(job_url, wait_until='domcontentloaded')
            time.sleep(random.uniform(2, 4))
            
            # Click Easy Apply button
            easy_apply_button = self.page.query_selector('button.jobs-apply-button, button[aria-label*="Easy Apply"]')
            
            if not easy_apply_button:
                self.logger.warning("⚠️  Easy Apply button not found")
                return {'success': False, 'reason': 'No Easy Apply button'}
            
            easy_apply_button.click()
            time.sleep(2)
            
            # Handle multi-step application
            max_steps = 10
            current_step = 0
            
            while current_step < max_steps:
                # Check if we're done
                if self.page.query_selector('button[aria-label*="Done"], button:has-text("Done")'):
                    self.logger.info("✅ Application submitted successfully!")
                    return {'success': True, 'reason': 'Applied successfully'}
                
                # Check for "Next" or "Review" or "Submit" button
                next_button = self.page.query_selector('button[aria-label*="Continue"], button[aria-label*="Next"], button[aria-label*="Review"], button[aria-label*="Submit application"]')
                
                if not next_button:
                    # Check if human action is required
                    if self._requires_human_action():
                        return {'success': False, 'reason': 'Requires human action', 'human_action_needed': True}
                    break
                
                # Fill out current page
                self._fill_application_page(resume_path, cover_letter_path)
                
                # Click next
                time.sleep(random.uniform(1, 2))
                next_button.click()
                time.sleep(random.uniform(2, 3))
                
                current_step += 1
            
            # Final submit
            submit_button = self.page.query_selector('button[aria-label*="Submit application"]')
            if submit_button:
                submit_button.click()
                time.sleep(3)
                self.logger.info("✅ Application submitted!")
                return {'success': True, 'reason': 'Applied successfully'}
            
            return {'success': False, 'reason': 'Could not complete application'}
            
        except Exception as e:
            self.logger.error(f"Error applying to job: {e}")
            return {'success': False, 'reason': f'Error: {str(e)}'}
    
    def _fill_application_page(self, resume_path='', cover_letter_path=''):
        """Fill out application form fields"""
        try:
            # Upload resume if needed
            file_input = self.page.query_selector('input[type="file"]')
            if file_input and resume_path and Path(resume_path).exists():
                file_input.set_input_files(resume_path)
                time.sleep(1)
            
            # Fill text inputs
            text_inputs = self.page.query_selector_all('input[type="text"], input[type="email"], input[type="tel"]')
            
            for input_field in text_inputs:
                try:
                    label = self._get_field_label(input_field)
                    value = self._get_answer_for_field(label)
                    
                    if value:
                        input_field.fill(value)
                        time.sleep(random.uniform(0.3, 0.7))
                except:
                    continue
            
            # Handle radio buttons and checkboxes
            self._handle_radio_and_checkboxes()
            
            # Handle dropdowns
            self._handle_dropdowns()
            
        except Exception as e:
            self.logger.error(f"Error filling form: {e}")
    
    def _get_field_label(self, element):
        """Get label text for form field"""
        try:
            # Try to find associated label
            field_id = element.get_attribute('id')
            if field_id:
                label = self.page.query_selector(f'label[for="{field_id}"]')
                if label:
                    return label.inner_text().lower()
            
            # Try parent label
            parent = element.evaluate('el => el.parentElement')
            if parent:
                label = self.page.query_selector('label')
                if label:
                    return label.inner_text().lower()
            
            # Use placeholder or name attribute
            placeholder = element.get_attribute('placeholder')
            if placeholder:
                return placeholder.lower()
            
            name = element.get_attribute('name')
            if name:
                return name.lower()
            
            return ''
        except:
            return ''
    
    def _get_answer_for_field(self, label):
        """Get appropriate answer based on field label"""
        label_lower = label.lower()
        
        personal_info = self.profile.get('personal_info', {})
        answers = self.profile.get('application_answers', {})
        
        # Personal info mappings
        if 'first' in label_lower and 'name' in label_lower:
            return personal_info.get('first_name', '')
        elif 'last' in label_lower and 'name' in label_lower:
            return personal_info.get('last_name', '')
        elif 'email' in label_lower:
            return personal_info.get('email', '')
        elif 'phone' in label_lower:
            return personal_info.get('phone', '')
        elif 'city' in label_lower:
            return personal_info.get('location', {}).get('city', '')
        
        # Work authorization
        elif 'sponsor' in label_lower or 'visa' in label_lower:
            return answers.get('require_sponsorship', '')
        elif 'authorized' in label_lower or 'work authorization' in label_lower:
            return answers.get('work_authorization', {}).get('canada', '')
        
        # Experience
        elif 'year' in label_lower and 'experience' in label_lower:
            return answers.get('years_of_experience', '')
        
        # Salary
        elif 'salary' in label_lower or 'compensation' in label_lower:
            return answers.get('expected_salary', {}).get('min', '')
        
        return ''
    
    def _handle_radio_and_checkboxes(self):
        """Handle radio buttons and checkboxes"""
        try:
            answers = self.profile.get('application_answers', {})
            
            # Common patterns
            radio_groups = self.page.query_selector_all('[role="radiogroup"], fieldset')
            
            for group in radio_groups:
                label_text = group.inner_text().lower()
                
                # Sponsorship
                if 'sponsor' in label_text:
                    self._select_radio_option(group, answers.get('require_sponsorship', 'Yes'))
                
                # Disability
                elif 'disabilit' in label_text:
                    self._select_radio_option(group, answers.get('disability', 'Prefer not to say'))
                
                # Gender
                elif 'gender' in label_text:
                    self._select_radio_option(group, answers.get('gender', 'Prefer not to say'))
                
                # Veteran
                elif 'veteran' in label_text:
                    self._select_radio_option(group, answers.get('veteran_status', 'I am not a protected veteran'))
        except:
            pass
    
    def _select_radio_option(self, group, desired_value):
        """Select radio option matching desired value"""
        try:
            options = group.query_selector_all('input[type="radio"], label')
            for option in options:
                if desired_value.lower() in option.inner_text().lower():
                    option.click()
                    return
        except:
            pass
    
    def _handle_dropdowns(self):
        """Handle dropdown selections"""
        try:
            selects = self.page.query_selector_all('select')
            
            for select in selects:
                try:
                    # Get all options
                    options = select.query_selector_all('option')
                    
                    # Try to select based on common patterns
                    label = self._get_field_label(select)
                    
                    if 'gender' in label.lower():
                        self._select_option_by_text(select, 'Prefer not to say')
                    elif 'race' in label.lower() or 'ethnicity' in label.lower():
                        self._select_option_by_text(select, 'Prefer not to say')
                except:
                    continue
        except:
            pass
    
    def _select_option_by_text(self, select, text):
        """Select option by text"""
        try:
            select.select_option(label=text)
        except:
            pass
    
    def _requires_human_action(self):
        """Check if human action is required"""
        # Check for CAPTCHA
        if self.page.query_selector('[class*="captcha"], [id*="captcha"]'):
            self.logger.warning("⚠️  CAPTCHA detected - human action required")
            return True
        
        # Check for complex questions
        if self.page.query_selector('textarea'):
            self.logger.warning("⚠️  Essay question detected - human action required")
            return True
        
        return False
