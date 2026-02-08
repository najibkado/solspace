import html
import re

from django import template
from django.utils.safestring import mark_safe

register = template.Library()


@register.filter(name='render_markdown')
def render_markdown(value):
    """Simple markdown-to-HTML renderer for AI responses."""
    if not value:
        return ''

    text = html.escape(str(value))

    # Code blocks
    text = re.sub(
        r'```(\w*)\n(.*?)```',
        r'<pre class="bg-gray-800 text-green-300 p-3 rounded-lg overflow-x-auto text-sm my-2"><code>\2</code></pre>',
        text,
        flags=re.DOTALL,
    )

    # Inline code
    text = re.sub(r'`([^`]+)`', r'<code class="bg-gray-100 px-1 rounded text-sm">\1</code>', text)

    # Bold
    text = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', text)

    # Italic
    text = re.sub(r'\*(.+?)\*', r'<em>\1</em>', text)

    # Headers
    text = re.sub(r'^### (.+)$', r'<h4 class="font-semibold text-base mt-3 mb-1">\1</h4>', text, flags=re.MULTILINE)
    text = re.sub(r'^## (.+)$', r'<h3 class="font-semibold text-lg mt-3 mb-1">\1</h3>', text, flags=re.MULTILINE)
    text = re.sub(r'^# (.+)$', r'<h2 class="font-bold text-xl mt-3 mb-1">\1</h2>', text, flags=re.MULTILINE)

    # Unordered lists
    text = re.sub(r'^[*\-] (.+)$', r'<li class="ml-4">\1</li>', text, flags=re.MULTILINE)

    # Numbered lists
    text = re.sub(r'^\d+\. (.+)$', r'<li class="ml-4 list-decimal">\1</li>', text, flags=re.MULTILINE)

    # Paragraphs (double newlines)
    text = re.sub(r'\n\n', '</p><p class="my-2">', text)

    # Single newlines to <br>
    text = text.replace('\n', '<br>')

    return mark_safe(f'<div class="prose prose-sm max-w-none"><p class="my-2">{text}</p></div>')
