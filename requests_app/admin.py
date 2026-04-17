from django.contrib import admin
from .models import (
    Roles,
    Users,
    Clients,
    Services,
    RequestStatuses,
    Priorities,
    Requests,
    RequestComments,
    RequestHistory,
    Attachments,
)

admin.site.register(Roles)
admin.site.register(Users)
admin.site.register(Clients)
admin.site.register(Services)
admin.site.register(RequestStatuses)
admin.site.register(Priorities)
admin.site.register(Requests)
admin.site.register(RequestComments)
admin.site.register(RequestHistory)
admin.site.register(Attachments)