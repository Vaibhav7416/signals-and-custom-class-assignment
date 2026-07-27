from django.shortcuts import render


def index(request):
    """Interactive UI explaining the three signal proofs + Rectangle class."""
    return render(request, "demoapp/index.html")
