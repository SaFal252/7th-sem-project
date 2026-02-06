"""
Serializers for Screening models
"""
from rest_framework import serializers
from .models import Resume, JobDescription, ScreeningResult


class ResumeSerializer(serializers.ModelSerializer):
    """Serializer for Resume model."""

    class Meta:
        model = Resume
        fields = [
            'id', 'file', 'file_name', 'file_type', 'extracted_text',
            'email', 'phone', 'skills', 'experience_years', 'education',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class ResumeUploadSerializer(serializers.Serializer):
    """Serializer for resume upload."""

    file = serializers.FileField(required=True)
    job_description = serializers.CharField(required=True)


class JobDescriptionSerializer(serializers.ModelSerializer):
    """Serializer for JobDescription model."""

    class Meta:
        model = JobDescription
        fields = [
            'id', 'title', 'description', 'required_skills',
            'preferred_skills', 'min_experience', 'max_experience',
            'education_required', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class ScreeningResultSerializer(serializers.ModelSerializer):
    """Serializer for ScreeningResult model."""

    resume_name = serializers.CharField(source='resume.file_name', read_only=True)
    job_title = serializers.CharField(source='job_description.title', read_only=True)

    class Meta:
        model = ScreeningResult
        fields = [
            'id', 'resume', 'job_description', 'match_score',
            'skills_match_score', 'experience_match_score',
            'matched_skills', 'missing_skills', 'analysis_notes',
            'created_at', 'updated_at', 'resume_name', 'job_title'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class ScreeningRequestSerializer(serializers.Serializer):
    """Serializer for screening request."""

    resume_id = serializers.IntegerField(required=True)
    job_description_id = serializers.IntegerField(required=True)


class ScreeningResponseSerializer(serializers.Serializer):
    """Serializer for screening response."""

    success = serializers.BooleanField()
    match_score = serializers.FloatField()
    skills_match_score = serializers.FloatField()
    experience_match_score = serializers.FloatField()
    matched_skills = serializers.ListField(child=serializers.CharField())
    missing_skills = serializers.ListField(child=serializers.CharField())
    extracted_info = serializers.DictField()
    analysis_notes = serializers.CharField()
