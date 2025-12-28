from django.contrib import admin
from .models import Consignor, Consignee, Bilty
from .models import Vehicle, Driver

admin.site.register(Consignor)
admin.site.register(Consignee)
admin.site.register(Bilty)
admin.site.register(Vehicle)
admin.site.register(Driver)

