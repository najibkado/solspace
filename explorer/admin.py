from django.contrib import admin
from .models import Project, ProjectFile, Solution, Component, Message


class ProjectFileInline(admin.TabularInline):
    model = ProjectFile
    extra = 0


class SolutionInline(admin.TabularInline):
    model = Solution
    extra = 0
    fields = ('title', 'architecture_pattern', 'estimated_cost_tier', 'complexity', 'order')


@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = ('title', 'created_at')
    inlines = [ProjectFileInline, SolutionInline]


class ComponentInline(admin.TabularInline):
    model = Component
    extra = 0


@admin.register(Solution)
class SolutionAdmin(admin.ModelAdmin):
    list_display = ('title', 'project', 'architecture_pattern', 'estimated_cost_tier', 'complexity')
    inlines = [ComponentInline]


@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ('solution', 'role', 'created_at')
