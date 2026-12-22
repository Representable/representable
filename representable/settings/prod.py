from .base import *
import os

# https://help.heroku.com/J2R1S4T8/can-heroku-force-an-application-to-use-ssl-tls
SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
SECURE_SSL_REDIRECT = True

SECURE_CONTENT_TYPE_NOSNIFF = True

SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
X_FRAME_OPTIONS = "DENY"

# only allow requests from domain
ALLOWED_HOSTS = [
    "www.representable.org",
    "representable.org",
    "www.representable-dev.herokuapp.com",
    "representable-dev.herokuapp.com",
]

DEBUG = False

MIXPANEL_TOKEN = "d0cc0bfda7587bccdb286d10deeac993"

RECAPTCHA_PUBLIC = "6Lcz7BsaAAAAAPZw-gbTKcIoAZcw55QqVxe3PWzz"
RECAPTCHA_PRIVATE = os.getenv("RECAPTCHA_PRIVATE")
CHECK_CAPTCHA_SUBMIT = True

DEBUG_PROPAGATE_EXCEPTIONS = True

# Fail loudly if collectstatic missed a file, and cache-bust static file names
STORAGES = {
    **STORAGES,
    "staticfiles": {
        "BACKEND": "whitenoise.storage.CompressedManifestStaticFilesStorage"
    },
}

# Send Django logs to stdout so the hosting provider collects them
LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "handlers": {"console": {"class": "logging.StreamHandler"}},
    "loggers": {"django": {"handlers": ["console"], "level": "INFO"}},
}
