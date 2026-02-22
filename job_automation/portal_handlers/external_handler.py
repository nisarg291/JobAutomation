"""
External Portal Handler
Handles applications on Workday, Greenhouse, Lever, and other portals
"""
import time
import random
from pathlib import Path


class ExternalPortalHandler:
    """Handle applications on external job portals"""
    
    def __init__(self, page, profile, logger):
        self.page = page
        self.profile = profile
        self.logger = logger
    
    def detect_portal_type(self, url):
        """Detect which portal system is being used"""
        url_lower = url.lower()
        
        if 'myworkdayjobs.com' in url_lower or 'workday' in url_lower:
            return 'workday'
        elif 'greenhouse.io' in url_lower or 'boards.greenhouse.io' in url_lower:
            return 'greenhouse'
        elif 'lever.co' in url_lower or 'jobs.lever.co' in url_lower:
            return 'lever'
        elif 'ashbyhq.com' in url_lower:
            return 'ashby'
        elif 'smartrecruiters.com' in url_lower:
            return 'smartrecruiters'
        else:
            return 'generic'
    
    def apply_to_external_job(self, job_url, resume_path='', cover_letter_path=''):
        """Apply to job on external portal"""
        try:
            portal_type = self.detect_portal_type(job_url)
            self.logger.info(f"🌐 Detected portal: {portal_type}")
            
            self.page.goto(job_url, wait_until='domcontentloaded', timeout=30000)
            time.sleep(random.uniform(2, 4))
            
            # Try to click "Apply" button
            apply_button = self._find_apply_button()
            if apply_button:
                apply_button.click()
                time.sleep(2)
            
            # Handle account creation or login if needed
            if self._needs_account_creation():
                self.logger.info("Creating account...")
                self._create_account()
            elif self._needs_login():
                self.logger.info("Logging in...")
                self._login()
            
            # Fill application form based on portal type
            if portal_type == 'workday':
                return self._fill_workday_application(resume_path, cover_letter_path)
            elif portal_type == 'greenhouse':
                return self._fill_greenhouse_application(resume_path, cover_letter_path)
            elif portal_type == 'lever':
                return self._fill_lever_application(resume_path, cover_letter_path)
            else:
                return self._fill_generic_application(resume_path, cover_letter_path)
                
        except Exception as e:
            self.logger.error(f"Error applying to external job: {e}")
            return {'success': False, 'reason': f'Error: {str(e)}'}
    
    def _find_apply_button(self):
        """Find and return the apply button"""
        selectors = [
            'button:has-text("Apply")',
            'a:has-text("Apply")',
            'button:has-text("Apply for this job")',
            'button[data-qa="apply"]',
            'button[id*="apply"]',
            '.apply-button',
            '#apply-button'
        ]
        
        for selector in selectors:
            try:
                button = self.page.query_selector(selector)
                if button and button.is_visible():
                    return button
            except:
                continue
        
        return None
    
    def _needs_account_creation(self):
        """Check if account creation is needed"""
        indicators = [
            'input[name="email"]',
            'input[type="email"]',
            'create an account',
            'sign up',
            'register'
        ]
        
        page_text = self.page.content().lower()
        
        for indicator in indicators:
            if indicator in page_text and 'password' in page_text:
                return True
        
        return False
    
    def _needs_login(self):
        """Check if login is needed"""
        selectors = [
            'input[type="password"]',
            'button:has-text("Sign in")',
            'button:has-text("Log in")'
        ]
        
        for selector in selectors:
            if self.page.query_selector(selector):
                return True
        
        return False
    
    def _create_account(self):
        """Create account on portal"""
        try:
            credentials = self.profile.get('job_portal_credentials', {})
            personal_info = self.profile.get('personal_info', {})
            
            # Fill email
            email_input = self.page.query_selector('input[type="email"], input[name="email"]')
            if email_input:
                email_input.fill(credentials.get('email', ''))
                time.sleep(0.5)
            
            # Fill password
            password_inputs = self.page.query_selector_all('input[type="password"]')
            for pwd_input in password_inputs:
                pwd_input.fill(credentials.get('password', ''))
                time.sleep(0.5)
            
            # Fill first name
            first_name_input = self.page.query_selector('input[name*="first"], input[placeholder*="First"]')
            if first_name_input:
                first_name_input.fill(personal_info.get('first_name', ''))
                time.sleep(0.5)
            
            # Fill last name
            last_name_input = self.page.query_selector('input[name*="last"], input[placeholder*="Last"]')
            if last_name_input:
                last_name_input.fill(personal_info.get('last_name', ''))
                time.sleep(0.5)
            
            # Click create account button
            create_button = self.page.query_selector('button:has-text("Create"), button:has-text("Sign up"), button:has-text("Register")')
            if create_button:
                create_button.click()
                time.sleep(3)
                self.logger.info("✅ Account created")
            
        except Exception as e:
            self.logger.error(f"Error creating account: {e}")
    
    def _login(self):
        """Login to existing account"""
        try:
            credentials = self.profile.get('job_portal_credentials', {})
            
            # Fill email
            email_input = self.page.query_selector('input[type="email"], input[name="email"], input[name="username"]')
            if email_input:
                email_input.fill(credentials.get('email', ''))
                time.sleep(0.5)
            
            # Fill password
            password_input = self.page.query_selector('input[type="password"]')
            if password_input:
                password_input.fill(credentials.get('password', ''))
                time.sleep(0.5)
            
            # Click login button
            login_button = self.page.query_selector('button:has-text("Sign in"), button:has-text("Log in"), button[type="submit"]')
            if login_button:
                login_button.click()
                time.sleep(3)
                self.logger.info("✅ Logged in")
            
        except Exception as e:
            self.logger.error(f"Error logging in: {e}")
    
    def _fill_workday_application(self, resume_path, cover_letter_path):
        """Fill Workday application form"""
        try:
            # Workday has multiple steps
            max_steps = 15
            current_step = 0
            
            while current_step < max_steps:
                # Fill current page
                self._fill_form_fields()
                
                # Upload resume if file upload present
                if resume_path:
                    self._upload_file(resume_path, 'resume')
                
                if cover_letter_path:
                    self._upload_file(cover_letter_path, 'cover')
                
                # Look for Next/Continue button
                next_button = self.page.query_selector('button:has-text("Next"), button:has-text("Continue"), button:has-text("Save and Continue")')
                
                if not next_button:
                    # Check for Submit button
                    submit_button = self.page.query_selector('button:has-text("Submit"), button:has-text("Submit Application")')
                    if submit_button:
                        submit_button.click()
                        time.sleep(3)
                        self.logger.info("✅ Workday application submitted")
                        return {'success': True, 'reason': 'Applied successfully'}
                    break
                
                next_button.click()
                time.sleep(random.uniform(2, 3))
                current_step += 1
            
            return {'success': False, 'reason': 'Could not complete application'}
            
        except Exception as e:
            self.logger.error(f"Error filling Workday form: {e}")
            return {'success': False, 'reason': str(e)}
    
    def _fill_greenhouse_application(self, resume_path, cover_letter_path):
        """Fill Greenhouse application form"""
        try:
            # Fill all form fields
            self._fill_form_fields()
            
            # Upload files
            if resume_path:
                self._upload_file(resume_path, 'resume')
            
            if cover_letter_path:
                self._upload_file(cover_letter_path, 'cover')
            
            time.sleep(2)
            
            # Submit application
            submit_button = self.page.query_selector('button:has-text("Submit"), input[value*="Submit"]')
            if submit_button:
                submit_button.click()
                time.sleep(3)
                self.logger.info("✅ Greenhouse application submitted")
                return {'success': True, 'reason': 'Applied successfully'}
            
            return {'success': False, 'reason': 'Submit button not found'}
            
        except Exception as e:
            self.logger.error(f"Error filling Greenhouse form: {e}")
            return {'success': False, 'reason': str(e)}
    
    def _fill_lever_application(self, resume_path, cover_letter_path):
        """Fill Lever application form"""
        try:
            # Fill form fields
            self._fill_form_fields()
            
            # Upload files
            if resume_path:
                self._upload_file(resume_path, 'resume')
            
            if cover_letter_path:
                self._upload_file(cover_letter_path, 'cover')
            
            time.sleep(2)
            
            # Submit
            submit_button = self.page.query_selector('button:has-text("Submit"), button.template-btn-submit')
            if submit_button:
                submit_button.click()
                time.sleep(3)
                self.logger.info("✅ Lever application submitted")
                return {'success': True, 'reason': 'Applied successfully'}
            
            return {'success': False, 'reason': 'Submit button not found'}
            
        except Exception as e:
            self.logger.error(f"Error filling Lever form: {e}")
            return {'success': False, 'reason': str(e)}
    
    def _fill_generic_application(self, resume_path, cover_letter_path):
        """Fill generic application form"""
        try:
            self._fill_form_fields()
            
            if resume_path:
                self._upload_file(resume_path, 'resume')
            
            if cover_letter_path:
                self._upload_file(cover_letter_path, 'cover')
            
            time.sleep(2)
            
            # Try to find and click submit
            submit_selectors = [
                'button:has-text("Submit")',
                'button[type="submit"]',
                'input[type="submit"]',
                'button:has-text("Apply")'
            ]
            
            for selector in submit_selectors:
                submit_button = self.page.query_selector(selector)
                if submit_button:
                    submit_button.click()
                    time.sleep(3)
                    self.logger.info("✅ Application submitted")
                    return {'success': True, 'reason': 'Applied successfully'}
            
            return {'success': False, 'reason': 'Submit button not found'}
            
        except Exception as e:
            return {'success': False, 'reason': str(e)}
    
    def _fill_form_fields(self):
        """Fill all form fields with profile data"""
        try:
            personal_info = self.profile.get('personal_info', {})
            answers = self.profile.get('application_answers', {})
            
            # Get all input fields
            inputs = self.page.query_selector_all('input[type="text"], input[type="email"], input[type="tel"], textarea')
            
            for input_field in inputs:
                try:
                    # Get field identifier
                    name = input_field.get_attribute('name') or ''
                    placeholder = input_field.get_attribute('placeholder') or ''
                    field_id = input_field.get_attribute('id') or ''
                    
                    field_text = f"{name} {placeholder} {field_id}".lower()
                    
                    # Map to appropriate value
                    value = self._get_value_for_field(field_text)
                    
                    if value:
                        input_field.fill(str(value))
                        time.sleep(random.uniform(0.3, 0.7))
                        
                except Exception as e:
                    continue
            
            # Handle selects
            selects = self.page.query_selector_all('select')
            for select in selects:
                try:
                    name = select.get_attribute('name') or ''
                    field_id = select.get_attribute('id') or ''
                    field_text = f"{name} {field_id}".lower()
                    
                    if 'gender' in field_text:
                        self._select_option(select, answers.get('gender', 'Prefer not to say'))
                    elif 'race' in field_text or 'ethnicity' in field_text:
                        self._select_option(select, answers.get('race_ethnicity', 'Prefer not to say'))
                    elif 'veteran' in field_text:
                        self._select_option(select, answers.get('veteran_status', 'I am not a protected veteran'))
                except:
                    continue
                    
        except Exception as e:
            self.logger.error(f"Error filling fields: {e}")
    
    def _get_value_for_field(self, field_text):
        """Get appropriate value for a form field"""
        personal_info = self.profile.get('personal_info', {})
        answers = self.profile.get('application_answers', {})
        
        if 'first' in field_text and 'name' in field_text:
            return personal_info.get('first_name', '')
        elif 'last' in field_text and 'name' in field_text:
            return personal_info.get('last_name', '')
        elif 'email' in field_text:
            return personal_info.get('email', '')
        elif 'phone' in field_text:
            return personal_info.get('phone', '')
        elif 'city' in field_text:
            return personal_info.get('location', {}).get('city', '')
        elif 'linkedin' in field_text:
            return personal_info.get('linkedin', '')
        elif 'sponsor' in field_text:
            return answers.get('require_sponsorship', 'Yes')
        elif 'year' in field_text and 'experience' in field_text:
            return answers.get('years_of_experience', '')
        elif 'salary' in field_text:
            return answers.get('expected_salary', {}).get('min', '')
        
        return ''
    
    def _upload_file(self, file_path, file_type='resume'):
        """Upload file (resume or cover letter)"""
        try:
            if not Path(file_path).exists():
                return
            
            # Find file input
            selectors = [
                f'input[type="file"][name*="{file_type}"]',
                f'input[type="file"][id*="{file_type}"]',
                'input[type="file"]'
            ]
            
            for selector in selectors:
                file_input = self.page.query_selector(selector)
                if file_input:
                    file_input.set_input_files(file_path)
                    time.sleep(1)
                    self.logger.info(f"✅ Uploaded {file_type}")
                    return
                    
        except Exception as e:
            self.logger.error(f"Error uploading file: {e}")
    
    def _select_option(self, select_element, text):
        """Select option in dropdown"""
        try:
            select_element.select_option(label=text)
        except:
            try:
                # Try by value
                select_element.select_option(value=text)
            except:
                pass
