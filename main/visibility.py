"""
Who may see a community. A private one is for its author and the administrators
of the organization it was submitted to.
"""
from django.db.models import Q


def _own_or_administered(user):
    return Q(user=user) | Q(organization__in=user.get_organizations())


def listable_by(user, communities):
    """Narrows a queryset to what this user may see in a list, map or export."""
    public = Q(admin_approved=True) & ~Q(private=True)
    if user.is_authenticated:
        return communities.filter(public | _own_or_administered(user))
    return communities.filter(public)


def can_open(user, community):
    """Whether someone who has the community's full ID may open it."""
    if not community.private:
        return True
    if not user.is_authenticated:
        return False
    return community.user_id == user.id or bool(
        community.organization_id and user.is_org_admin(community.organization_id)
    )
