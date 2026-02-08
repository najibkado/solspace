import uuid
from django.db import models


class Project(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    title = models.CharField(max_length=255)
    problem_statement = models.TextField()
    constraints = models.TextField(blank=True, default='')
    raw_ai_response = models.TextField(blank=True, default='')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.title


class ProjectFile(models.Model):
    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name='files')
    file = models.FileField(upload_to='project_files/')
    original_filename = models.CharField(max_length=255)
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.original_filename


class Solution(models.Model):
    COST_TIERS = [
        ('low', 'Low'),
        ('medium', 'Medium'),
        ('high', 'High'),
        ('very_high', 'Very High'),
    ]
    COMPLEXITY_LEVELS = [
        ('simple', 'Simple'),
        ('moderate', 'Moderate'),
        ('complex', 'Complex'),
        ('very_complex', 'Very Complex'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name='solutions')
    title = models.CharField(max_length=255)
    summary = models.TextField()
    architecture_pattern = models.CharField(max_length=255, blank=True, default='')
    pros = models.JSONField(default=list)
    cons = models.JSONField(default=list)
    estimated_cost_tier = models.CharField(max_length=20, choices=COST_TIERS, default='medium')
    complexity = models.CharField(max_length=20, choices=COMPLEXITY_LEVELS, default='moderate')
    order = models.IntegerField(default=0)

    class Meta:
        ordering = ['order']

    def __str__(self):
        return self.title


class Component(models.Model):
    solution = models.ForeignKey(Solution, on_delete=models.CASCADE, related_name='components')
    name = models.CharField(max_length=255)
    service_name = models.CharField(max_length=255)
    role = models.CharField(max_length=255)
    description = models.TextField(blank=True, default='')
    order = models.IntegerField(default=0)

    class Meta:
        ordering = ['order']

    def __str__(self):
        return f"{self.name} ({self.service_name})"


class Message(models.Model):
    ROLES = [
        ('user', 'User'),
        ('assistant', 'Assistant'),
    ]

    solution = models.ForeignKey(Solution, on_delete=models.CASCADE, related_name='messages')
    role = models.CharField(max_length=10, choices=ROLES)
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['created_at']

    def __str__(self):
        return f"{self.role}: {self.content[:50]}"
