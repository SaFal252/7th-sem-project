"""
App configuration for screening app
"""
from django.apps import AppConfig


class ScreeningConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'screening'
    verbose_name = 'Resume Screening'
