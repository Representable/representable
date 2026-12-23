"""
The account pages. Each is a Vue page that signs people in and out and manages
passwords through django-allauth's API, under /_allauth/. These routes come
before allauth's own, so its links and emails lead here.
"""

from urllib.parse import urlencode

from django.conf import settings
from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import redirect
from django.urls import reverse
from django.utils.http import url_has_allowed_host_and_scheme
from django.views import View

from .vue_page import render_vue_page

# the key from a password reset email, kept out of the address bar and so out of analytics
PASSWORD_RESET_KEY_SESSION_NAME = "password_reset_key"
URL_WITHOUT_KEY = "set-password"


def render_account_page(request, page_component, title, page_data=None):
    return render_vue_page(
        request,
        page_component,
        page_data=page_data,
        title=title,
        is_search_indexed=False,
        # text-page styles would restyle Vuetify's inputs
        is_text_page=page_component != "PasswordPage",
    )


def safe_next_url(request):
    """Where to go after signing in, only if it is on this site"""
    next_url = request.GET.get("next", "")
    is_safe = url_has_allowed_host_and_scheme(
        next_url, allowed_hosts={request.get_host()}, require_https=request.is_secure()
    )
    return next_url if is_safe else ""


class LoginAndSignupPage(View):
    """One page with both forms"""

    def get(self, request):
        next_url = safe_next_url(request)
        if request.user.is_authenticated:
            return redirect(next_url or settings.LOGIN_REDIRECT_URL)
        google_query = {"process": "login", **({"next": next_url} if next_url else {})}
        return render_account_page(
            request,
            "LoginAndSignupPage",
            "Sign In",
            {
                "next_url": next_url,
                "google_login_url": reverse("google_login") + "?" + urlencode(google_query),
            },
        )


class LogoutPage(View):
    def get(self, request):
        if not request.user.is_authenticated:
            return redirect("main:index")
        return render_account_page(request, "LogoutPage", "Sign Out")


class RequestPasswordResetPage(View):
    def get(self, request):
        return render_account_page(request, "PasswordPage", "Password Reset", {"mode": "request"})


class ResetPasswordFromEmailPage(View):
    def get(self, request, uidb36, key):
        reset_key = f"{uidb36}-{key}"
        if reset_key != URL_WITHOUT_KEY:
            request.session[PASSWORD_RESET_KEY_SESSION_NAME] = reset_key
            return redirect(
                "account_reset_password_from_key", uidb36="set", key="password"
            )
        return render_account_page(
            request,
            "PasswordPage",
            "Change Password",
            {"mode": "reset", "reset_key": request.session.get(PASSWORD_RESET_KEY_SESSION_NAME, "")},
        )


class ChangePasswordPage(LoginRequiredMixin, View):
    def get(self, request):
        if not request.user.has_usable_password():
            return redirect("account_set_password")
        return render_account_page(request, "PasswordPage", "Change Password", {"mode": "change"})


class SetPasswordPage(LoginRequiredMixin, View):
    """For accounts made through Google, which start without a password"""

    def get(self, request):
        if request.user.has_usable_password():
            return redirect("account_change_password")
        return render_account_page(request, "PasswordPage", "Set Password", {"mode": "set"})


class ConfirmEmailPage(View):
    def get(self, request, key):
        return render_account_page(request, "ConfirmEmailPage", "Confirm E-mail Address", {"key": key})


class AccountNoticePage(View):
    notice = ""

    def get(self, request):
        return render_account_page(request, "AccountNoticePage", "Account", {"notice": self.notice})
