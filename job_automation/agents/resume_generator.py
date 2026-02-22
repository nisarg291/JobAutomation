"""
PDF Resume Generator
Creates professional ATS-friendly resumes
"""
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.enums import TA_LEFT, TA_CENTER
from reportlab.lib import colors
from datetime import datetime
from pathlib import Path


class ResumeGenerator:
    """Generate ATS-optimized PDF resumes"""
    
    def __init__(self, output_dir='resumes'):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.styles = getSampleStyleSheet()
        self._setup_custom_styles()
    
    def _setup_custom_styles(self):
        """Setup custom paragraph styles"""
        # Name style
        self.styles.add(ParagraphStyle(
            name='Name',
            parent=self.styles['Heading1'],
            fontSize=20,
            textColor=colors.HexColor('#1a1a1a'),
            spaceAfter=6,
            alignment=TA_CENTER
        ))
        
        # Contact info style
        self.styles.add(ParagraphStyle(
            name='Contact',
            parent=self.styles['Normal'],
            fontSize=10,
            textColor=colors.HexColor('#444444'),
            alignment=TA_CENTER,
            spaceAfter=12
        ))
        
        # Section heading
        self.styles.add(ParagraphStyle(
            name='SectionHeading',
            parent=self.styles['Heading2'],
            fontSize=14,
            textColor=colors.HexColor('#1a1a1a'),
            spaceAfter=6,
            spaceBefore=12,
            borderWidth=0,
            borderColor=colors.HexColor('#1a1a1a'),
            borderPadding=0,
            leftIndent=0
        ))
        
        # Job title
        self.styles.add(ParagraphStyle(
            name='JobTitle',
            parent=self.styles['Normal'],
            fontSize=11,
            textColor=colors.HexColor('#1a1a1a'),
            spaceAfter=2,
            fontName='Helvetica-Bold'
        ))
        
        # Company/dates
        self.styles.add(ParagraphStyle(
            name='CompanyDates',
            parent=self.styles['Normal'],
            fontSize=10,
            textColor=colors.HexColor('#666666'),
            spaceAfter=4
        ))
    
    def generate_resume(self, profile, tailored_content, job_title=''):
        """Generate a tailored resume PDF"""
        
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        safe_job_title = job_title.replace('/', '_').replace('\\', '_')[:50] if job_title else 'resume'
        filename = f"{safe_job_title}_{timestamp}.pdf"
        output_path = self.output_dir / filename
        
        doc = SimpleDocTemplate(
            str(output_path),
            pagesize=letter,
            rightMargin=0.75*inch,
            leftMargin=0.75*inch,
            topMargin=0.75*inch,
            bottomMargin=0.75*inch
        )
        
        story = []
        
        # Header - Name and Contact Info
        personal_info = profile.get('personal_info', {})
        name = f"{personal_info.get('first_name', '')} {personal_info.get('last_name', '')}"
        story.append(Paragraph(name, self.styles['Name']))
        
        # Contact information
        contact_parts = []
        if personal_info.get('email'):
            contact_parts.append(personal_info['email'])
        if personal_info.get('phone'):
            contact_parts.append(personal_info['phone'])
        if personal_info.get('linkedin'):
            contact_parts.append(personal_info['linkedin'])
        
        location = personal_info.get('location', {})
        if location.get('city'):
            location_str = f"{location.get('city', '')}, {location.get('state', '')} {location.get('country', '')}"
            contact_parts.append(location_str.strip())
        
        contact_info = ' | '.join(contact_parts)
        story.append(Paragraph(contact_info, self.styles['Contact']))
        story.append(Spacer(1, 0.2*inch))
        
        # Professional Summary
        if tailored_content and tailored_content.get('summary'):
            story.append(Paragraph("PROFESSIONAL SUMMARY", self.styles['SectionHeading']))
            story.append(Paragraph(tailored_content['summary'], self.styles['Normal']))
            story.append(Spacer(1, 0.15*inch))
        
        # Skills - Prioritized
        story.append(Paragraph("TECHNICAL SKILLS", self.styles['SectionHeading']))
        
        if tailored_content and tailored_content.get('skills_prioritized'):
            skills_text = ', '.join(tailored_content['skills_prioritized'])
        else:
            # Use original skills
            skills = profile.get('skills', {})
            all_skills = []
            for category, skill_list in skills.items():
                all_skills.extend(skill_list)
            skills_text = ', '.join(all_skills)
        
        story.append(Paragraph(skills_text, self.styles['Normal']))
        story.append(Spacer(1, 0.15*inch))
        
        # Professional Experience
        story.append(Paragraph("PROFESSIONAL EXPERIENCE", self.styles['SectionHeading']))
        
        if tailored_content and tailored_content.get('experience_tailored'):
            experiences = tailored_content['experience_tailored']
            for exp in experiences:
                # Job title
                story.append(Paragraph(exp.get('title', ''), self.styles['JobTitle']))
                
                # Company and dates
                company_date = f"{exp.get('company', '')} | {exp.get('dates', '')}"
                story.append(Paragraph(company_date, self.styles['CompanyDates']))
                
                # Highlights
                for highlight in exp.get('highlights', []):
                    bullet = f"• {highlight}"
                    story.append(Paragraph(bullet, self.styles['Normal']))
                
                story.append(Spacer(1, 0.1*inch))
        else:
            # Use original experience
            for exp in profile.get('experience', []):
                story.append(Paragraph(exp.get('title', ''), self.styles['JobTitle']))
                company_date = f"{exp.get('company', '')} | {exp.get('start_date', '')} - {exp.get('end_date', '')}"
                story.append(Paragraph(company_date, self.styles['CompanyDates']))
                story.append(Paragraph(f"• {exp.get('description', '')}", self.styles['Normal']))
                story.append(Spacer(1, 0.1*inch))
        
        # Projects
        if tailored_content and tailored_content.get('projects_relevant'):
            story.append(Paragraph("RELEVANT PROJECTS", self.styles['SectionHeading']))
            for project in tailored_content['projects_relevant']:
                story.append(Paragraph(project.get('name', ''), self.styles['JobTitle']))
                story.append(Paragraph(project.get('description', ''), self.styles['Normal']))
                tech = ', '.join(project.get('technologies', []))
                story.append(Paragraph(f"<i>Technologies: {tech}</i>", self.styles['Normal']))
                story.append(Spacer(1, 0.1*inch))
        elif profile.get('projects'):
            story.append(Paragraph("PROJECTS", self.styles['SectionHeading']))
            for project in profile.get('projects', [])[:2]:  # Top 2 projects
                story.append(Paragraph(project.get('name', ''), self.styles['JobTitle']))
                story.append(Paragraph(project.get('description', ''), self.styles['Normal']))
                tech = ', '.join(project.get('technologies', []))
                story.append(Paragraph(f"<i>Technologies: {tech}</i>", self.styles['Normal']))
                story.append(Spacer(1, 0.1*inch))
        
        # Education
        story.append(Paragraph("EDUCATION", self.styles['SectionHeading']))
        for edu in profile.get('education', []):
            degree_info = f"{edu.get('degree', '')} - {edu.get('institution', '')}"
            story.append(Paragraph(degree_info, self.styles['JobTitle']))
            grad_info = f"Graduated: {edu.get('graduation_year', '')}"
            if edu.get('gpa'):
                grad_info += f" | GPA: {edu['gpa']}"
            story.append(Paragraph(grad_info, self.styles['Normal']))
            story.append(Spacer(1, 0.1*inch))
        
        # Certifications
        if profile.get('certifications'):
            story.append(Paragraph("CERTIFICATIONS", self.styles['SectionHeading']))
            for cert in profile.get('certifications', []):
                cert_text = f"• {cert.get('name', '')} - {cert.get('issuer', '')} ({cert.get('date', '')})"
                story.append(Paragraph(cert_text, self.styles['Normal']))
        
        # Build PDF
        doc.build(story)
        
        print(f"✅ Resume generated: {output_path}")
        return str(output_path)


class CoverLetterGenerator:
    """Generate cover letter PDFs"""
    
    def __init__(self, output_dir='cover_letters'):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
    
    def generate_cover_letter(self, cover_letter_text, profile, company_name, job_title=''):
        """Generate cover letter PDF"""
        
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        safe_company = company_name.replace('/', '_').replace('\\', '_')[:50]
        filename = f"CL_{safe_company}_{timestamp}.pdf"
        output_path = self.output_dir / filename
        
        doc = SimpleDocTemplate(
            str(output_path),
            pagesize=letter,
            rightMargin=1*inch,
            leftMargin=1*inch,
            topMargin=1*inch,
            bottomMargin=1*inch
        )
        
        styles = getSampleStyleSheet()
        story = []
        
        # Add date
        today = datetime.now().strftime('%B %d, %Y')
        story.append(Paragraph(today, styles['Normal']))
        story.append(Spacer(1, 0.2*inch))
        
        # Add cover letter content
        # Split into paragraphs
        paragraphs = cover_letter_text.split('\n\n')
        
        for para in paragraphs:
            if para.strip():
                story.append(Paragraph(para.strip(), styles['Normal']))
                story.append(Spacer(1, 0.15*inch))
        
        # Build PDF
        doc.build(story)
        
        print(f"✅ Cover letter generated: {output_path}")
        return str(output_path)
