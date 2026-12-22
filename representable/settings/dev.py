from .base import *
import os

ALLOWED_HOSTS = ["*"]

SECURE_SSL_REDIRECT = False

DEBUG = True
# DEBUG = False

MIXPANEL_TOKEN = "ce31fc3e8e15a16619bb3672f9c25407"

# testing keys - if you want to do work with recaptcha on dev, copy the public
# keys from prod -- if you don't have the recaptcha private key in your
# os environment, it won't work if we verify on the backend. It's available in the bitwarden. the checkbox will
# still need to be checked unless you change the CHECK_CAPTCHA_SUBMIT setting here
RECAPTCHA_PUBLIC = "6LeIxAcTAAAAAJcZVRqyHh71UMIEGNQ_MXjiZKhI"
RECAPTCHA_PRIVATE = os.getenv("RECAPTCHA_PRIVATE_DEV")
CHECK_CAPTCHA_SUBMIT = False
SKIP_UNCONFIGURED_SERVICES = True

LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'handlers': {
        'file': {
            'level': 'DEBUG',
            'class': 'logging.FileHandler',
            'filename': 'debug.log',
        },
    },
    'loggers': {
        'django': {
            'handlers': ['file'],
            'level': 'DEBUG',
            'propagate': True,
        },
        # query logging would write street addresses and emails to debug.log
        'django.db.backends': {
            'level': 'INFO',
        },
    },
}
# Print outgoing email to the runserver console instead of sending it
MAILERS = {"default": {"BACKEND": "django.core.mail.backends.console.EmailBackend"}}
