from django.utils.text import slugify
import uuid
import hashlib


def generate_unique_slug(model, source_text):
    """
    return unique slug if origin slug is exist.
    eg: `foo-bar` => `foo-bar-1`

    :param `model` is Class model.
    :param `field` is specific field for title.

    Source: https://djangosnippets.org/snippets/10643/
    """
    base_slug = slugify(source_text)
    if base_slug == "":
        base_slug = "partner"
    unique_slug = base_slug
    suffix_number = 1
    while model.objects.filter(slug=unique_slug).exists():
        unique_slug = "%s-%d" % (base_slug, suffix_number)
        suffix_number += 1
    return unique_slug


def shorten_at_space(text, max_length=35):
    """Cuts text at the last space before max_length, or at max_length."""
    last_space = text.rfind(" ", 0, max_length)
    return text[:max_length if last_space == -1 else last_space]


def generate_unique_token(drive_name):
    # adapted from: https://stackoverflow.com/questions/55062799/how-can-i-send-url-with-users-unique-id-and-token-in-django
    salt = uuid.uuid4().hex + drive_name
    return hashlib.sha256(salt.encode("utf-8")).hexdigest()
