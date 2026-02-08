import json
import logging
import re

import anthropic
from django.conf import settings

from .prompts import SOLUTION_GENERATION_SYSTEM, SOLUTION_GENERATION_USER, QA_SYSTEM

logger = logging.getLogger(__name__)


def _use_mock():
    return getattr(settings, 'USE_MOCK_AI', False)


def _get_client():
    return anthropic.Anthropic(api_key=settings.ANTHROPIC_API_KEY)


def _extract_json_array(text):
    """Extract a JSON array from text, handling markdown code blocks."""
    match = re.search(r'```(?:json)?\s*(\[.*?])\s*```', text, re.DOTALL)
    if match:
        return json.loads(match.group(1))
    match = re.search(r'\[.*]', text, re.DOTALL)
    if match:
        return json.loads(match.group(0))
    raise ValueError("No JSON array found in response")


def _mock_solutions(project):
    """Return realistic mock solutions for testing without API key."""
    return [
        {
            "title": "Serverless Event-Driven",
            "summary": "A fully serverless architecture using Lambda, API Gateway, and DynamoDB. Minimal operational overhead with automatic scaling.",
            "architecture_pattern": "Serverless",
            "pros": ["No servers to manage", "Pay-per-use pricing", "Auto-scales to zero", "Fast time to market"],
            "cons": ["Cold start latency", "29s Lambda timeout limit", "Vendor lock-in", "Complex debugging"],
            "estimated_cost_tier": "low",
            "complexity": "simple",
            "components": [
                {"name": "API Layer", "service_name": "Amazon API Gateway", "role": "REST API endpoint", "description": "Handles HTTP requests and routes to Lambda functions"},
                {"name": "Compute", "service_name": "AWS Lambda", "role": "Business logic", "description": "Stateless functions for processing requests"},
                {"name": "Database", "service_name": "Amazon DynamoDB", "role": "Data persistence", "description": "NoSQL database for fast key-value lookups"},
                {"name": "Storage", "service_name": "Amazon S3", "role": "File storage", "description": "Object storage for uploads and static assets"},
                {"name": "CDN", "service_name": "Amazon CloudFront", "role": "Content delivery", "description": "Edge caching for static content and API acceleration"},
            ]
        },
        {
            "title": "Containerized Microservices",
            "summary": "Container-based architecture using ECS Fargate with ALB for load balancing. Good balance of control and managed infrastructure.",
            "architecture_pattern": "Microservices",
            "pros": ["Portable containers", "Independent service scaling", "Technology flexibility", "Strong isolation"],
            "cons": ["Higher base cost", "Service mesh complexity", "Distributed tracing needed", "More moving parts"],
            "estimated_cost_tier": "medium",
            "complexity": "moderate",
            "components": [
                {"name": "Load Balancer", "service_name": "Elastic Load Balancing", "role": "Traffic distribution", "description": "ALB distributes traffic across container tasks"},
                {"name": "Container Platform", "service_name": "Amazon ECS Fargate", "role": "Container orchestration", "description": "Serverless container runtime, no EC2 management"},
                {"name": "Database", "service_name": "Amazon RDS", "role": "Relational data store", "description": "Managed PostgreSQL for structured data"},
                {"name": "Cache", "service_name": "Amazon ElastiCache", "role": "In-memory caching", "description": "Redis cache for session and query caching"},
                {"name": "Queue", "service_name": "Amazon SQS", "role": "Async messaging", "description": "Decouples services with message queues"},
                {"name": "Registry", "service_name": "Amazon ECR", "role": "Container images", "description": "Private Docker image registry"},
            ]
        },
        {
            "title": "Event-Driven with Step Functions",
            "summary": "Orchestrated workflows using Step Functions for complex multi-step processes. Ideal for business processes with branching logic.",
            "architecture_pattern": "Event-Driven / Orchestration",
            "pros": ["Visual workflow editor", "Built-in retry/error handling", "Audit trail", "Long-running workflows"],
            "cons": ["State transition costs", "Learning curve", "25K event history limit", "Tight AWS coupling"],
            "estimated_cost_tier": "medium",
            "complexity": "moderate",
            "components": [
                {"name": "Orchestrator", "service_name": "AWS Step Functions", "role": "Workflow coordination", "description": "Manages multi-step business processes with state machines"},
                {"name": "Event Bus", "service_name": "Amazon EventBridge", "role": "Event routing", "description": "Central event bus connecting services"},
                {"name": "Compute", "service_name": "AWS Lambda", "role": "Task execution", "description": "Individual workflow step handlers"},
                {"name": "Notifications", "service_name": "Amazon SNS", "role": "Fan-out messaging", "description": "Pub/sub for notifications and alerts"},
                {"name": "Storage", "service_name": "Amazon S3", "role": "Data lake", "description": "Stores workflow artifacts and results"},
            ]
        },
        {
            "title": "Kubernetes on EKS",
            "summary": "Full Kubernetes deployment on EKS for maximum portability and control. Best for teams with K8s expertise and multi-cloud strategy.",
            "architecture_pattern": "Kubernetes / Cloud-Native",
            "pros": ["Multi-cloud portable", "Rich ecosystem (Helm, Istio)", "Fine-grained control", "Community support"],
            "cons": ["Steep learning curve", "Higher operational cost", "Cluster management overhead", "Requires K8s expertise"],
            "estimated_cost_tier": "high",
            "complexity": "complex",
            "components": [
                {"name": "Cluster", "service_name": "Amazon EKS", "role": "Kubernetes control plane", "description": "Managed Kubernetes cluster"},
                {"name": "Node Group", "service_name": "Amazon EC2", "role": "Worker nodes", "description": "Auto-scaling node groups for pod scheduling"},
                {"name": "Ingress", "service_name": "AWS Load Balancer Controller", "role": "Traffic routing", "description": "Kubernetes-native ingress with ALB"},
                {"name": "Database", "service_name": "Amazon Aurora", "role": "Relational database", "description": "MySQL/PostgreSQL-compatible serverless database"},
                {"name": "Monitoring", "service_name": "Amazon CloudWatch", "role": "Observability", "description": "Metrics, logs, and container insights"},
                {"name": "Secrets", "service_name": "AWS Secrets Manager", "role": "Secret management", "description": "Securely stores API keys and credentials"},
            ]
        },
    ]


def _mock_qa_answer(solution, question):
    """Return a mock Q&A answer for testing."""
    return (
        f"Great question about **{solution.title}**!\n\n"
        f"Regarding: *\"{question}\"*\n\n"
        f"This {solution.architecture_pattern} architecture is designed with the following considerations:\n\n"
        f"### Key Points\n"
        f"- The **{solution.components.first().service_name if solution.components.exists() else 'core service'}** "
        f"handles the primary workload\n"
        f"- Cost is estimated at **{solution.get_estimated_cost_tier_display()}** tier\n"
        f"- Complexity level: **{solution.get_complexity_display()}**\n\n"
        f"For a production deployment, I'd recommend starting with a proof-of-concept "
        f"to validate the architecture against your specific requirements.\n\n"
        f"Would you like me to elaborate on any specific component?"
    )


def _save_solutions(project, solutions_data):
    """Create Solution and Component objects from parsed data."""
    from explorer.models import Solution, Component

    created = []
    for i, sol in enumerate(solutions_data):
        solution = Solution.objects.create(
            project=project,
            title=sol.get('title', f'Solution {i + 1}'),
            summary=sol.get('summary', ''),
            architecture_pattern=sol.get('architecture_pattern', ''),
            pros=sol.get('pros', []),
            cons=sol.get('cons', []),
            estimated_cost_tier=sol.get('estimated_cost_tier', 'medium'),
            complexity=sol.get('complexity', 'moderate'),
            order=i,
        )
        for j, comp in enumerate(sol.get('components', [])):
            Component.objects.create(
                solution=solution,
                name=comp.get('name', ''),
                service_name=comp.get('service_name', ''),
                role=comp.get('role', ''),
                description=comp.get('description', ''),
                order=j,
            )
        created.append(solution)
    return created


def generate_solutions(project):
    """Generate solution architectures for a project."""
    if _use_mock():
        solutions_data = _mock_solutions(project)
        project.raw_ai_response = json.dumps(solutions_data, indent=2)
        project.save(update_fields=['raw_ai_response'])
        return _save_solutions(project, solutions_data)

    file_context = ''
    for pf in project.files.all():
        try:
            content = pf.file.read().decode('utf-8', errors='replace')
            file_context += f"\n--- File: {pf.original_filename} ---\n{content}\n"
        except Exception:
            file_context += f"\n--- File: {pf.original_filename} (could not read) ---\n"

    user_message = SOLUTION_GENERATION_USER.format(
        title=project.title,
        problem_statement=project.problem_statement,
        constraints=project.constraints or 'None specified',
        file_context=file_context.strip() if file_context.strip() else 'No files attached.',
    )

    client = _get_client()
    response = client.messages.create(
        model=settings.ANTHROPIC_MODEL,
        max_tokens=4096,
        temperature=0.7,
        system=SOLUTION_GENERATION_SYSTEM,
        messages=[{'role': 'user', 'content': user_message}],
    )

    raw_text = response.content[0].text
    project.raw_ai_response = raw_text
    project.save(update_fields=['raw_ai_response'])

    solutions_data = _extract_json_array(raw_text)
    return _save_solutions(project, solutions_data)


def ask_about_solution(solution, question):
    """Send a follow-up question about a specific solution."""
    from explorer.models import Message

    Message.objects.create(solution=solution, role='user', content=question)

    if _use_mock():
        answer = _mock_qa_answer(solution, question)
        Message.objects.create(solution=solution, role='assistant', content=answer)
        return answer

    components_text = '\n'.join(
        f"- {c.name} ({c.service_name}): {c.role}" for c in solution.components.all()
    )

    system_text = QA_SYSTEM.format(
        title=solution.title,
        architecture_pattern=solution.architecture_pattern,
        summary=solution.summary,
        components=components_text,
        pros=', '.join(solution.pros),
        cons=', '.join(solution.cons),
        cost_tier=solution.get_estimated_cost_tier_display(),
        complexity=solution.get_complexity_display(),
    )

    messages = []
    for msg in solution.messages.all():
        messages.append({'role': msg.role, 'content': msg.content})

    client = _get_client()
    response = client.messages.create(
        model=settings.ANTHROPIC_MODEL,
        max_tokens=2048,
        temperature=0.5,
        system=system_text,
        messages=messages,
    )

    answer = response.content[0].text
    Message.objects.create(solution=solution, role='assistant', content=answer)
    return answer
