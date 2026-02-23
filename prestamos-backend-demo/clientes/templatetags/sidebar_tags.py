from django import template

register = template.Library()


@register.simple_tag
def is_active(request, url):
    """
    Evalúa si la URL actual coincide exactamente con la URL proporcionada.
    """
    if url == '/':   
        return 'active' if request.path == url else ''
    return 'active' if request.path.startswith(url) else ''
