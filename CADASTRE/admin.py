from django.contrib import admin
from .models import Plan, Coordinate, UserMap

class PlanAdmin(admin.ModelAdmin):
    list_display = ('plannumber', 'area', 'location', 'surveyor', 'coordinatesystem', 'date')
    search_fields = ['plannumber', 'location', 'surveyor']

class CoordinateAdmin(admin.ModelAdmin):
    list_display = ('pillarnumber', 'eastings', 'northings', 'plan')
    search_fields = ['pillarnumber', 'plan__plannumber']
    list_filter = ('plan',)

class UserMapAdmin(admin.ModelAdmin):
    list_display = ('user', 'plan')
    list_filter = ('user', 'plan')
    filter_horizontal = ('coordinates',)

admin.site.register(Plan, PlanAdmin)
admin.site.register(Coordinate, CoordinateAdmin)
admin.site.register(UserMap, UserMapAdmin)

