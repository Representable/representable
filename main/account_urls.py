from django.urls import path, re_path

from .views import accounts

# the same paths and names as allauth's, so reverse() and its emails find these
urlpatterns = [
    path("login/", accounts.LoginAndSignupPage.as_view(), name="account_login"),
    path("signup/", accounts.LoginAndSignupPage.as_view(), name="account_signup"),
    path("logout/", accounts.LogoutPage.as_view(), name="account_logout"),
    path("password/reset/", accounts.RequestPasswordResetPage.as_view(), name="account_reset_password"),
    path(
        "password/reset/done/",
        accounts.AccountNoticePage.as_view(notice="password_reset_sent"),
        name="account_reset_password_done",
    ),
    path(
        "password/reset/key/done/",
        accounts.AccountNoticePage.as_view(notice="password_changed"),
        name="account_reset_password_from_key_done",
    ),
    re_path(
        r"^password/reset/key/(?P<uidb36>[0-9A-Za-z]+)-(?P<key>.+)/$",
        accounts.ResetPasswordFromEmailPage.as_view(),
        name="account_reset_password_from_key",
    ),
    path("password/change/", accounts.ChangePasswordPage.as_view(), name="account_change_password"),
    path("password/set/", accounts.SetPasswordPage.as_view(), name="account_set_password"),
    path(
        "confirm-email/",
        accounts.AccountNoticePage.as_view(notice="verification_sent"),
        name="account_email_verification_sent",
    ),
    re_path(
        r"^confirm-email/(?P<key>[-:\w]+)/$",
        accounts.ConfirmEmailPage.as_view(),
        name="account_confirm_email",
    ),
]
