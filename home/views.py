from django.views.generic import TemplateView
from django.shortcuts import render

from products.models import Category


class HomePageView(TemplateView):
    template_name = "home/index.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        context["categories"] = Category.objects.all()

        return context

def page_not_found(request, exception):
    return render(
        request,
        "404.html",
        status=404
    )
