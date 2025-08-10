from django.db.models import Q
from rest_framework import viewsets, status, serializers
from rest_framework.decorators import action
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from django.contrib.auth import get_user_model

from .models import Project, Task
from .serializers import ProjectSerializer, TaskSerializer, UserSerializer
from .permissions import IsProjectMember, IsProjectOwnerOrMember

User = get_user_model()


class ProjectViewSet(viewsets.ModelViewSet):
    queryset = Project.objects.all()
    serializer_class = ProjectSerializer
    permission_classes = [IsProjectOwnerOrMember]

    def get_queryset(self):
        return Project.objects.filter(Q(owner=self.request.user) | Q(members__in=[self.request.user])).distinct()

    def perform_create(self, serializer):
        project = serializer.save(owner=self.request.user)
        project.members.add(self.request.user)

    @action(detail=True, methods=['get'])
    def members(self, request, pk=None):
        project = get_object_or_404(self.get_queryset(), pk=pk)

        members = project.members.all()
        serializer = UserSerializer(members, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)


class TaskViewSet(viewsets.ModelViewSet):
    queryset = Task.objects.all()
    serializer_class = TaskSerializer

    def get_queryset(self):
        project_pk = self.kwargs.get('project_pk')
        if project_pk:
            # Filter tasks to only include those for the current project
            return self.queryset.filter(project__pk=project_pk)
        return self.queryset.none()

    def get_serializer_context(self):
        context = super().get_serializer_context()
        project_pk = self.kwargs.get('project_pk')
        if project_pk:
            try:
                context['project'] = Project.objects.get(pk=project_pk)
            except Project.DoesNotExist:
                pass
        return context

    def perform_create(self, serializer):
        project = self.get_serializer_context().get('project')
        if not project:
            raise serializers.ValidationError({"project": "Project not found or invalid."})

        serializer.save(created_by=self.request.user, project=project)

    def get_permissions(self):
        if self.action in ['create', 'list']:
            self.permission_classes = [IsProjectMember]
        return super().get_permissions()