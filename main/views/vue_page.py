"""The Django side of a page that Vue draws: one template, naming the component."""
from django.middleware.csrf import get_token
from django.shortcuts import render
from django.views.generic import View

# scripts that define globals some pages still read
MAP_LOOKUP_SCRIPTS = (
    "main/js/components/states.js",
    "main/feature-lookup-tables/feature-lookup-tables.js",
    "main/feature-lookup-tables/state-codes.js",
)


def render_vue_page(
    request,
    page_component,
    page_data=None,
    title="",
    classic_scripts=(),
    is_search_indexed=True,
    status=200,
    page_type="",
    is_text_page=True,
):
    context = {
        "vue_page": {"component": page_component, "data": page_data or {}},
        "title": title,
        "classic_scripts": classic_scripts,
        "is_search_indexed": is_search_indexed,
        # read by the navbar and footer
        "page_type": page_type,
        # text pages get the "prose" typography; maps must not
        "is_text_page": is_text_page,
    }
    get_token(request)  # the page may call the API, which needs the CSRF cookie
    return render(request, "main/vue_page.html", context, status=status)


class VuePageView(View):
    """A page whose component needs at most a few values from the server."""

    page_component = None
    title = ""
    classic_scripts = ()

    def get_page_data(self):
        return {}

    def get(self, request, *args, **kwargs):
        return render_vue_page(
            request,
            self.page_component,
            page_data=self.get_page_data(),
            title=self.title,
            classic_scripts=self.classic_scripts,
        )


def page_not_found(request, exception):
    return render_vue_page(request, "NotFoundPage", title="Page not found", status=404)
