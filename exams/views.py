from django.shortcuts import render

# Create your views here.
# exams/views.py
from rest_framework import viewsets, mixins, status
from rest_framework.response import Response
from rest_framework.decorators import action, api_view, permission_classes
from rest_framework.permissions import IsAuthenticated, IsAdminUser, AllowAny
from .models import Exam, Submission
from .serializers import (
    ExamSerializer, SubmissionCreateSerializer, SubmissionSerializer
)
from .permissions import AdminOrAPIKeyPermission

class ExamViewSet(viewsets.ModelViewSet):
    """
    - Students (JWT): can list/retrieve exams (IsAuthenticated)
    - Admins or API key (microservice): can create/update/destroy
    """
    queryset = Exam.objects.all()
    serializer_class = ExamSerializer

    def get_permissions(self):
        if self.action in ["list", "retrieve"]:
            return [IsAuthenticated()]
        # writes need admin or API key
        return [AdminOrAPIKeyPermission()]

    @action(detail=True, methods=["post"], permission_classes=[IsAuthenticated])
    def submit(self, request, pk=None):
        """Students submit answers to an exam and get a score."""
        exam = self.get_object()
        ser = SubmissionCreateSerializer(data=request.data, context={"request": request, "exam": exam})
        ser.is_valid(raise_exception=True)
        submission = ser.save()
        return Response(SubmissionSerializer(submission).data, status=status.HTTP_201_CREATED)

class ResultViewSet(mixins.ListModelMixin, mixins.RetrieveModelMixin, viewsets.GenericViewSet):
    """Students view their own results."""
    serializer_class = SubmissionSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Submission.objects.filter(student=self.request.user).order_by("-submitted_at")
