"""
Views for Resume Screening API
"""
import logging
from django.shortcuts import get_object_or_404
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.parsers import MultiPartParser, FormParser

from .models import Resume, JobDescription, ScreeningResult
from .serializers import (
    ResumeSerializer,
    JobDescriptionSerializer,
    ScreeningResultSerializer,
    ScreeningRequestSerializer,
)
from .nlp_service import ResumeAnalyzer, extract_text_from_file

logger = logging.getLogger(__name__)


class ResumeViewSet(viewsets.ModelViewSet):
    """ViewSet for managing resumes."""
    
    serializer_class = ResumeSerializer
    permission_classes = [IsAuthenticated]
    parser_classes = [MultiPartParser, FormParser]

    def get_queryset(self):
        """Return resumes for current user."""
        return Resume.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        """Create a new resume."""
        serializer.save(user=self.request.user)

    def create(self, request, *args, **kwargs):
        return super().create(request, *args, **kwargs)

    @action(detail=False, methods=['get'])
    def history(self, request):
        """Get user's resume history."""
        resumes = self.get_queryset()
        serializer = self.get_serializer(resumes, many=True)
        return Response(serializer.data)


class JobDescriptionViewSet(viewsets.ModelViewSet):
    """ViewSet for managing job descriptions."""
    
    serializer_class = JobDescriptionSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        """Return job descriptions for current user."""
        return JobDescription.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        """Create a new job description."""
        serializer.save(user=self.request.user)

    def create(self, request, *args, **kwargs):
        return super().create(request, *args, **kwargs)

    def list(self, request, *args, **kwargs):
        return super().list(request, *args, **kwargs)


class ScreeningView(APIView):
    """View for resume screening analysis."""
    
    permission_classes = [IsAuthenticated]
    parser_classes = [MultiPartParser, FormParser]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.analyzer = ResumeAnalyzer()

    def post(self, request):
        """Analyze resume against job description."""
        try:
            # Get uploaded file
            resume_file = request.FILES.get('resume')
            job_description_text = request.data.get('job_description', '')

            if not resume_file:
                return Response(
                    {'error': 'Resume file is required'},
                    status=status.HTTP_400_BAD_REQUEST
                )

            if not job_description_text:
                return Response(
                    {'error': 'Job description is required'},
                    status=status.HTTP_400_BAD_REQUEST
                )

            # Extract text from resume
            resume_text = extract_text_from_file(resume_file)

            if not resume_text.strip():
                return Response(
                    {'error': 'Could not extract text from resume'},
                    status=status.HTTP_400_BAD_REQUEST
                )

            # Analyze resume
            result = self.analyzer.analyze(resume_text, job_description_text)

            if not result.get('success'):
                return Response(
                    {'error': result.get('error', 'Analysis failed')},
                    status=status.HTTP_500_INTERNAL_SERVER_ERROR
                )

            # Prepare response
            response_data = {
                'match_score': result['match_score'],
                'skills_match_score': result['skills_match_score'],
                'experience_match_score': result['experience_match_score'],
                'matched_skills': result['matched_skills'],
                'missing_skills': result['missing_skills'],
                'extracted_info': result['extracted_info'],
                'analysis_notes': result['analysis_notes'],
            }

            return Response(response_data, status=status.HTTP_200_OK)

        except Exception as e:
            logger.error(f"Screening error: {e}")
            return Response(
                {'error': str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


class ScreeningHistoryView(APIView):
    """View for screening history."""
    
    permission_classes = [IsAuthenticated]

    def get(self, request):
        """Get screening history for current user."""
        results = ScreeningResult.objects.filter(
            resume__user=request.user
        ).select_related('resume', 'job_description')
        
        serializer = ScreeningResultSerializer(results, many=True)
        return Response(serializer.data)
