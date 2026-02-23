
def project_url(request):
    project_url = request.build_absolute_uri('/')
    return {'PROJECT_URL': project_url}
