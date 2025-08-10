from rest_framework import serializers
from .models import Project, Task
from django.contrib.auth import get_user_model

User = get_user_model()

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'email']

class ProjectSerializer(serializers.ModelSerializer):
    owner = UserSerializer(read_only=True)
    members = UserSerializer(many=True, read_only=True)
    member_ids = serializers.PrimaryKeyRelatedField(
        many=True,
        queryset=User.objects.all(),
        source='members',
        write_only=True
    )

    class Meta:
        model = Project
        fields = '__all__'

    def validate_member_ids(self, value):
        if self.context['request'].user not in value:
            value.append(self.context['request'].user)
        return value


class TaskSerializer(serializers.ModelSerializer):
    assignee_ids = serializers.PrimaryKeyRelatedField(
        many=True,
        # This queryset will be filtered dynamically in __init__
        queryset=User.objects.none(),
        source='assignees',
        write_only=True
    )
    assignees = serializers.SlugRelatedField(
        many=True,
        read_only=True,
        slug_field='username'
    )

    class Meta:
        model = Task
        fields = ['id', 'assignees', 'title', 'description',
                  'status', 'due_date', 'created_at', 'updated_at',
                  'assignee_ids', 'created_by']
        read_only_fields = ['created_by']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        project = self.context.get('project')
        if project:
            self.fields['assignee_ids'].queryset = project.members.all()
        else:
            self.fields['assignee_ids'].queryset = User.objects.none()