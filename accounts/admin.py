from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User, VendorProfile


class CustomUserAdmin(UserAdmin):
    list_display = ('email', 'username', 'role', 'is_active', 'date_joined')
    list_filter = ('role', 'is_active', 'is_staff')
    search_fields = ('email', 'username', 'first_name', 'last_name')
    ordering = ('-date_joined',)
    fieldsets = UserAdmin.fieldsets + (
        ('Extra Info', {'fields': ('role', 'phone_number', 'address', 'city', 'state', 'zip_code', 'avatar')}),
    )


class VendorProfileAdmin(admin.ModelAdmin):
    list_display = ('store_name', 'user', 'is_approved', 'created_at')
    list_filter = ('is_approved',)
    search_fields = ('store_name', 'user__email')
    actions = ['approve_vendors', 'disapprove_vendors']

    @admin.action(description='Approve selected vendors')
    def approve_vendors(self, request, queryset):
        queryset.update(is_approved=True)

    @admin.action(description='Disapprove selected vendors')
    def disapprove_vendors(self, request, queryset):
        queryset.update(is_approved=False)


admin.site.register(User, CustomUserAdmin)
admin.site.register(VendorProfile, VendorProfileAdmin)

admin.site.site_header = 'ShopHub'
admin.site.site_title = 'ShopHub Admin'
admin.site.index_title = 'Administration Dashboard'
