"""
Admin configuration for screening app
"""
from django.contrib import admin
from .models import Resume, JobDescription, ScreeningResult


@admin.register(Resume)
class ResumeAdmin(admin.ModelAdmin):
    """Admin configuration for Resume model."""
    
    list_display = ('file_name', 'user', 'email', 'experience_years', 'created_at')
    list_filter = ('user', 'created_at')
    search_fields = ('file_name', 'email', 'skills')
    readonly_fields = ('created_at', 'updated_at')


@admin.register(JobDescription)
class JobDescriptionAdmin(admin.ModelAdmin):
    """Admin configuration for JobDescription model."""
    
    list_display = ('title', 'user', 'min_experience', 'created_at')
    list_filter = ('user', 'created_at')
    search_fields = ('title', 'description', 'required_skills')
    readonly_fields = ('created_at', 'updated_at')


@admin.register(ScreeningResult)
class ScreeningResultAdmin(admin.ModelAdmin):
    """Admin configuration for ScreeningResult model."""
    
    list_display = ('resume', 'job_description', 'match_score', 'skills_match_score', 'created_at')
    list_filter = ('job_description', 'created_at')
    search_fields = ('resume__file_name', 'job_description__title')
    readonly_fields = ('created_at', 'updated_at')
