from django.shortcuts import get_object_or_404
from rest_framework import permissions

from projects.models import Project


class IsProjectMember(permissions.BasePermission):
    def has_permission(self, request, view):
        project_id = view.kwargs.get('project_pk')
        if project_id:
            project = get_object_or_404(Project, id=project_id)
            return request.user in project.members.all()
        return False

    def has_object_permission(self, request, view, obj):
        if hasattr(obj, 'members'):
            return request.user in obj.members.all()
        elif hasattr(obj, 'project'):
            return request.user in obj.project.members.all()
        return False

class IsProjectOwner(permissions.BasePermission):
    def has_object_permission(self, request, view, obj):
        return obj.owner == request.user

class IsProjectOwnerOrMember(permissions.BasePermission):
    def has_object_permission(self, request, view, obj):
        is_owner = obj.owner == request.user
        is_member = request.user in obj.members.all()

        return is_owner or is_member

class IsTaskCreatorOrAssignee(permissions.BasePermission):
    def has_object_permission(self, request, view, obj):
        return request.user in obj.assignees.all() or request.user == obj.created_by

