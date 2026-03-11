from django.contrib import admin
from .models import Cart, CartItem


class CartItemInline(admin.TabularInline):
    model = CartItem
    extra = 0
    readonly_fields = ('subtotal',)

    def subtotal(self, obj):
        return f'${obj.subtotal}'
    subtotal.short_description = 'Subtotal'


class CartAdmin(admin.ModelAdmin):
    list_display = ('__str__', 'user', 'total_items', 'total_price', 'created_at')
    search_fields = ('user__email', 'session_key')
    readonly_fields = ('total_items', 'total_price')
    inlines = [CartItemInline]


admin.site.register(Cart, CartAdmin)
