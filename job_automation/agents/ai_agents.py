"""
AI Agents for job matching, resume tailoring, and cover letter generation
"""
from openai import OpenAI
import json
from pathlib import Path
from datetime import datetime


class JobMatcherAgent:
    """AI agent to score and evaluate job matches"""
    
    def __init__(self, api_key, model="gpt-4o-mini", cache=None):
        self.client = OpenAI(api_key=api_key)
        self.model = model
        self.cache = cache
    
    def analyze_job(self, job_description, profile):
        """Analyze job and return match score and decision"""
        
        # Check cache first
        cache_key = f"job_match_{hash(job_description)}"
        if self.cache:
            cached_result = self.cache.get(cache_key)
            if cached_result:
                return cached_result
        
        # Prepare profile summary
        profile_summary = self._create_profile_summary(profile)
        
        prompt = f"""You are an expert job matching AI. Analyze the following job description and candidate profile.

CANDIDATE PROFILE:
{profile_summary}

JOB DESCRIPTION:
{job_description}

Evaluate the match based on:
1. Required skills match
2. Experience level match
3. Education requirements
4. Role relevance
5. Technical stack alignment

Provide your response in JSON format:
{{
    "match_score": <number 0-100>,
    "decision": "<APPLY or SKIP>",
    "reasoning": "<brief explanation>",
    "key_matching_skills": ["skill1", "skill2", ...],
    "missing_requirements": ["req1", "req2", ...],
    "ats_keywords": ["keyword1", "keyword2", ...]
}}

Only recommend APPLY if match_score >= 90.
"""
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are an expert job matching AI that helps candidates find the best job opportunities."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.3
            )
            
            result_text = response.choices[0].message.content
            
            # Extract JSON from response
            if "```json" in result_text:
                result_text = result_text.split("```json")[1].split("```")[0].strip()
            elif "```" in result_text:
                result_text = result_text.split("```")[1].split("```")[0].strip()
            
            result = json.loads(result_text)
            
            # Cache the result
            if self.cache:
                self.cache.set(cache_key, result)
            
            return result
            
        except Exception as e:
            print(f"❌ Error in job matching: {e}")
            return {
                "match_score": 0,
                "decision": "SKIP",
                "reasoning": f"Error analyzing job: {str(e)}",
                "key_matching_skills": [],
                "missing_requirements": [],
                "ats_keywords": []
            }
    
    def _create_profile_summary(self, profile):
        """Create a summary of the candidate profile"""
        skills = []
        for category, skill_list in profile.get('skills', {}).items():
            skills.extend(skill_list)
        
        experience_summary = []
        for exp in profile.get('experience', []):
            experience_summary.append(
                f"- {exp['title']} at {exp['company']} ({exp['start_date']} - {exp['end_date']})"
            )
        
        education_summary = []
        for edu in profile.get('education', []):
            education_summary.append(f"- {edu['degree']} from {edu['institution']} ({edu['graduation_year']})")
        
        summary = f"""
Name: {profile.get('personal_info', {}).get('first_name')} {profile.get('personal_info', {}).get('last_name')}

Skills: {', '.join(skills)}

Experience:
{chr(10).join(experience_summary)}

Education:
{chr(10).join(education_summary)}

Years of Experience: {profile.get('application_answers', {}).get('years_of_experience', 'Not specified')}
"""
        return summary


class ResumeTailorAgent:
    """AI agent to tailor resume for specific job"""
    
    def __init__(self, api_key, model="gpt-4o-mini", cache=None):
        self.client = OpenAI(api_key=api_key)
        self.model = model
        self.cache = cache
    
    def tailor_resume(self, job_description, profile, ats_keywords, output_dir='resumes'):
        """Generate tailored resume content"""
        
        # Check cache
        cache_key = f"resume_{hash(job_description)}"
        if self.cache:
            cached_result = self.cache.get(cache_key)
            if cached_result:
                return cached_result
        
        prompt = f"""You are an expert resume writer specializing in ATS-optimized resumes.

Create a tailored resume based on this job description and candidate profile.

JOB DESCRIPTION:
{job_description}

CANDIDATE PROFILE:
{json.dumps(profile, indent=2)}

ATS KEYWORDS TO INCLUDE:
{', '.join(ats_keywords)}

REQUIREMENTS:
1. Optimize for ATS with 90-95% keyword match
2. Highlight relevant experience that matches the job
3. Reorder skills to prioritize job-relevant ones
4. Use strong action verbs
5. Quantify achievements where possible
6. Keep it concise and impactful
7. Include all ATS keywords naturally

Provide the resume content in JSON format:
{{
    "summary": "<professional summary optimized for this role>",
    "skills_prioritized": ["skill1", "skill2", ...],
    "experience_tailored": [
        {{
            "title": "...",
            "company": "...",
            "dates": "...",
            "highlights": ["highlight1", "highlight2", ...]
        }}
    ],
    "projects_relevant": [
        {{
            "name": "...",
            "description": "...",
            "technologies": ["tech1", "tech2"]
        }}
    ]
}}
"""
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are an expert ATS-optimized resume writer."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.4
            )
            
            result_text = response.choices[0].message.content
            
            # Extract JSON
            if "```json" in result_text:
                result_text = result_text.split("```json")[1].split("```")[0].strip()
            elif "```" in result_text:
                result_text = result_text.split("```")[1].split("```")[0].strip()
            
            tailored_content = json.loads(result_text)
            
            # Cache the result
            if self.cache:
                self.cache.set(cache_key, tailored_content)
            
            return tailored_content
            
        except Exception as e:
            print(f"❌ Error tailoring resume: {e}")
            return None


class CoverLetterAgent:
    """AI agent to generate cover letters"""
    
    def __init__(self, api_key, model="gpt-4o-mini", cache=None):
        self.client = OpenAI(api_key=api_key)
        self.model = model
        self.cache = cache
    
    def generate_cover_letter(self, job_description, company_name, role_title, profile):
        """Generate a customized cover letter"""
        
        # Check cache
        cache_key = f"cover_letter_{hash(job_description)}"
        if self.cache:
            cached_result = self.cache.get(cache_key)
            if cached_result:
                return cached_result
        
        candidate_name = f"{profile.get('personal_info', {}).get('first_name')} {profile.get('personal_info', {}).get('last_name')}"
        
        prompt = f"""You are an expert cover letter writer.

Write a compelling, personalized cover letter for this job application.

COMPANY: {company_name}
ROLE: {role_title}

JOB DESCRIPTION:
{job_description}

CANDIDATE: {candidate_name}
BACKGROUND: {self._get_candidate_background(profile)}

REQUIREMENTS:
1. Show genuine interest in the company and role
2. Highlight 2-3 most relevant achievements
3. Demonstrate culture fit
4. Keep it concise (250-300 words)
5. Professional but engaging tone
6. Specific examples over generic statements
7. Strong opening and closing

Provide the cover letter text directly, no JSON format needed.
Start with the greeting and end with the signature.
"""
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are an expert cover letter writer who creates compelling, personalized application letters."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.6
            )
            
            cover_letter = response.choices[0].message.content.strip()
            
            # Cache the result
            if self.cache:
                self.cache.set(cache_key, cover_letter)
            
            return cover_letter
            
        except Exception as e:
            print(f"❌ Error generating cover letter: {e}")
            return None
    
    def _get_candidate_background(self, profile):
        """Extract key background information"""
        experience = profile.get('experience', [])
        skills = []
        for category, skill_list in profile.get('skills', {}).items():
            skills.extend(skill_list[:3])  # Top 3 from each category
        
        background = f"Skills: {', '.join(skills[:10])}\n"
        
        if experience:
            latest_role = experience[0]
            background += f"Current/Latest Role: {latest_role['title']} at {latest_role['company']}\n"
            background += f"Key Achievement: {latest_role['description'][:200]}"
        
        return background
