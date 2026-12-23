"""The data behind the navbar, footer and cookie banner (SiteHeader/SiteFooter.vue)."""

from django import template
from django.middleware.csrf import get_token
from django.templatetags.static import static
from django.urls import reverse
from django.utils.translation import get_language
from django.utils.translation import gettext as _

register = template.Library()

# code, short name shown in the navbar, name shown in the menu
SITE_LANGUAGES = [
    ("en-us", "EN", "In English"),
    ("es", "ES", "En Español"),
    ("ar", "AR", "بالعربية"),
    ("hmn", "HMN", "Hmong"),
]


def link(title, url, **extra):
    return {"title": str(title), "url": url, **extra}


def page(title, name, *args, **extra):
    return link(title, reverse(name, args=args), **extra)


def organization_links(user):
    if not (user.is_authenticated and user.is_generic_admin()):
        return [page(_("Organizations"), "main:partner_welcome")]
    links = [
        page(org.name, "main:home_org", org.slug, org.id)
        for org in user.get_organizations()
    ]
    if len(links) > 1:
        return [{"title": _("My Organizations"), "children": links}]
    return links


@register.simple_tag(takes_context=True)
def site_chrome(context):
    request = context["request"]
    user = getattr(request, "user", None)
    signed_in = bool(user and user.is_authenticated)
    language = get_language() or "en-us"

    nav = organization_links(user) if user else []
    nav.append(
        {
            "title": _("Learn More"),
            "children": [
                page(_("FAQ"), "main:faq"),
                page(_("Redistricting Glossary"), "main:glossary"),
                page(_("Resources"), "main:resources"),
            ],
        }
    )
    nav.append(page(_("About"), "main:about"))
    nav.append(link(_("Blog"), "https://medium.com/representable", external=True))
    # kept apart from nav: the navbar puts it with the other account controls
    account = None
    if signed_in:
        account = {
            "title": _("My Account"),
            "children": [
                page(_("My communities"), "main:review"),
                page(_("Account Settings"), "main:dashboard"),
                page(_("Logout"), "account_logout"),
            ],
        }

    if signed_in:
        add_url = (
            "#drive-get-started-btn"
            if context.get("page_type") == "drive-page"
            else reverse("main:state_selection")
        )
        actions = [link(_("Add community"), add_url, variant="outlined")]
    else:
        actions = [
            page(_("Log in"), "account_login", variant="outlined", track="Log In Started"),
            page(_("Sign up"), "account_signup", variant="flat", track="Sign Up Started"),
        ]

    footer_columns = [
        [
            page(_("Add Your Community"), "main:state_selection"),
            page(_("View Communities"), "main:state_selection_map"),
            page(_("Create an Organization Profile"), "main:partner_welcome"),
        ]
        + ([page(_("My Communities"), "main:review")] if signed_in else []),
        [
            page(_("Privacy"), "main:privacy", external=True),
            page(_("Terms"), "main:terms", external=True),
            page(_("About"), "main:about", external=True),
            link(_("Blog"), "https://medium.com/representable", external=True),
        ],
        [
            page(_("Resources"), "main:resources"),
            page(_("FAQ"), "main:faq"),
            page(_("Redistricting Glossary"), "main:glossary"),
        ],
    ]

    return {
        "home_url": reverse("main:index"),
        "logo_url": static("img/logo-gradient.svg"),
        "wordmark_url": static("img/representable-text.svg"),
        "nav": nav,
        "account": account,
        "actions": actions,
        "language": next(
            (short for code, short, _name in SITE_LANGUAGES if code == language), "EN"
        ),
        "languages": [
            {"code": code, "title": name}
            for code, _short, name in SITE_LANGUAGES
            if code != language
        ],
        "set_language_url": reverse("set_language"),
        "csrf_token": get_token(request),
        "footer_columns": footer_columns,
        "contact_label": _("More questions? Reach out at"),
    }
