import os

if os.environ.get('MODE') == 'production':
    from .production import *
else:
    from .development import *
