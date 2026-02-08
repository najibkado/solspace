import logging

from django.shortcuts import render, get_object_or_404, redirect

from .forms import ProjectForm, AskForm
from .models import Project, ProjectFile, Solution
from .services.bedrock import generate_solutions, ask_about_solution

logger = logging.getLogger(__name__)


def home(request):
    projects = Project.objects.all()[:12]
    return render(request, 'explorer/home.html', {'projects': projects})


def project_create(request):
    if request.method == 'POST':
        form = ProjectForm(request.POST, request.FILES)
        if form.is_valid():
            project = form.save()
            files = request.FILES.getlist('files')
            for f in files:
                ProjectFile.objects.create(
                    project=project,
                    file=f,
                    original_filename=f.name,
                )
            return redirect('project_detail', pk=project.pk)
    else:
        form = ProjectForm()
    return render(request, 'explorer/project_create.html', {'form': form})


def project_detail(request, pk):
    project = get_object_or_404(Project, pk=pk)
    solutions = project.solutions.all()
    error = None

    if not solutions.exists():
        try:
            generate_solutions(project)
            solutions = project.solutions.all()
        except Exception as e:
            logger.exception("Failed to generate solutions")
            error = str(e)

    # Handle regenerate
    if request.method == 'POST' and 'regenerate' in request.POST:
        project.solutions.all().delete()
        project.raw_ai_response = ''
        project.save(update_fields=['raw_ai_response'])
        try:
            generate_solutions(project)
            solutions = project.solutions.all()
            error = None
        except Exception as e:
            logger.exception("Failed to regenerate solutions")
            error = str(e)

    return render(request, 'explorer/project_detail.html', {
        'project': project,
        'solutions': solutions,
        'error': error,
    })


def solution_detail(request, pk, solution_pk):
    solution = get_object_or_404(Solution, pk=solution_pk, project__pk=pk)
    messages = solution.messages.all()
    form = AskForm()
    return render(request, 'explorer/partials/solution_detail.html', {
        'solution': solution,
        'messages': messages,
        'form': form,
    })


def solution_ask(request, pk, solution_pk):
    solution = get_object_or_404(Solution, pk=solution_pk, project__pk=pk)
    error = None

    if request.method == 'POST':
        form = AskForm(request.POST)
        if form.is_valid():
            question = form.cleaned_data['question']
            try:
                ask_about_solution(solution, question)
            except Exception as e:
                logger.exception("Failed to get answer from Bedrock")
                error = str(e)

    messages = solution.messages.all()
    form = AskForm()
    return render(request, 'explorer/partials/qa_messages.html', {
        'solution': solution,
        'messages': messages,
        'form': form,
        'error': error,
    })
