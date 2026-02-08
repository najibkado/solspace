from django import forms
from .models import Project


class MultiFileInput(forms.FileInput):
    allow_multiple_selected = True


class ProjectForm(forms.ModelForm):
    files = forms.FileField(
        required=False,
        widget=MultiFileInput(attrs={'class': 'hidden', 'id': 'file-input'}),
    )

    class Meta:
        model = Project
        fields = ['title', 'problem_statement', 'constraints']
        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500',
                'placeholder': 'e.g., Real-time IoT Data Pipeline',
            }),
            'problem_statement': forms.Textarea(attrs={
                'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500',
                'rows': 6,
                'placeholder': 'Describe the problem you need to solve, the requirements, expected load, etc.',
            }),
            'constraints': forms.Textarea(attrs={
                'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500',
                'rows': 3,
                'placeholder': 'e.g., Budget under $500/mo, must use existing VPC, prefer serverless...',
            }),
        }


class AskForm(forms.Form):
    question = forms.CharField(
        widget=forms.Textarea(attrs={
            'class': 'w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500 text-sm',
            'rows': 2,
            'placeholder': 'Ask a follow-up question about this solution...',
        }),
    )
