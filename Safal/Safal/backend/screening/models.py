"""
Models for Resume Screening
"""
from django.db import models
from django.conf import settings


class Resume(models.Model):
    """Model to store uploaded resumes."""

    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('selected', 'Selected'),
        ('rejected', 'Rejected'),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='resumes'
    )
    file = models.FileField(upload_to='resumes/')
    file_name = models.CharField(max_length=255)
    file_type = models.CharField(max_length=10)
    extracted_text = models.TextField(blank=True, null=True)
    email = models.EmailField(blank=True, null=True)
    phone = models.CharField(max_length=20, blank=True, null=True)
    skills = models.JSONField(default=list, blank=True)
    experience_years = models.FloatField(default=0)
    education = models.JSONField(default=list, blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Resume'
        verbose_name_plural = 'Resumes'

    def __str__(self):
        return f"{self.file_name} - {self.user.email}"


class JobDescription(models.Model):
    """Model to store job descriptions."""

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='job_descriptions'
    )
    title = models.CharField(max_length=255)
    description = models.TextField()
    required_skills = models.JSONField(default=list)
    preferred_skills = models.JSONField(default=list, blank=True)
    min_experience = models.FloatField(default=0)
    max_experience = models.FloatField(default=None, null=True, blank=True)
    education_required = models.CharField(max_length=255, blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Job Description'
        verbose_name_plural = 'Job Descriptions'

    def __str__(self):
        return f"{self.title} - {self.user.email}"


class ScreeningResult(models.Model):
    """Model to store screening results."""

    resume = models.ForeignKey(
        Resume,
        on_delete=models.CASCADE,
        related_name='results'
    )
    job_description = models.ForeignKey(
        JobDescription,
        on_delete=models.CASCADE,
        related_name='results'
    )
    
    match_score = models.FloatField(default=0)
    skills_match_score = models.FloatField(default=0)
    experience_match_score = models.FloatField(default=0)
    matched_skills = models.JSONField(default=list, blank=True)
    missing_skills = models.JSONField(default=list, blank=True)
    analysis_notes = models.TextField(blank=True, null=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-match_score']
        verbose_name = 'Screening Result'
        verbose_name_plural = 'Screening Results'

    def __str__(self):
        return f"{self.resume.file_name} - {self.job_description.title}: {self.match_score}%"
