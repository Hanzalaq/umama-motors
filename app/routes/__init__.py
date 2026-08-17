from . import admin_auth
from . import admin_dashboard
from . import admin_inquiries
from . import admin_leads
from . import admin_media
from . import admin_settings
from . import admin_vehicles
from . import main

blueprints = [
    main.bp,
    admin_auth.bp,
    admin_dashboard.bp,
    admin_vehicles.bp,
    admin_leads.bp,
    admin_inquiries.bp,
    admin_media.bp,
    admin_settings.bp,
]
