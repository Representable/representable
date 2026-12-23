from allauth.account.models import EmailAddress


def primary_email_address(user):
    """
    Return the user's primary EmailAddress, creating it if they have none.

    Accounts made outside the signup form (createsuperuser, the admin site,
    fixtures) have no EmailAddress row.
    """
    email_address = EmailAddress.objects.filter(user=user).order_by("-primary", "pk").first()
    if email_address is None:
        email_address = EmailAddress.objects.create(
            user=user, email=user.email, primary=True
        )
    return email_address
