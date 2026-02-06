"""
URL configuration for screening app
"""
from django.urls import path, include
from rest_framework.routers import DefaultRouter

from .views import (
    ResumeViewSet,
    JobDescriptionViewSet,
    ScreeningView,
    ScreeningHistoryView,
)

app_name = 'screening'

router = DefaultRouter()
router.register(r'resumes', ResumeViewSet, basename='resume')
router.register(r'jobs', JobDescriptionViewSet, basename='job')

urlpatterns = [
    path('', include(router.urls)),
    path('analyze/', ScreeningView.as_view(), name='analyze'),
    path('history/', ScreeningHistoryView.as_view(), name='history'),
]
