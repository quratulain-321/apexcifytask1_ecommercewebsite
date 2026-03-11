from django.contrib import admin
from .models import Order, OrderItem, OrderStatusHistory


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    readonly_fields = ('product_name', 'product_price', 'quantity', 'subtotal')
    extra = 0


class OrderStatusHistoryInline(admin.TabularInline):
    model = OrderStatusHistory
    readonly_fields = ('status', 'note', 'changed_by', 'created_at')
    extra = 0


class OrderAdmin(admin.ModelAdmin):
    list_display = ('order_number', 'user', 'status', 'total', 'is_paid', 'created_at')
    list_filter = ('status', 'is_paid', 'created_at')
    search_fields = ('order_number', 'email', 'full_name')
    readonly_fields = ('order_number', 'subtotal', 'total')
    inlines = [OrderItemInline, OrderStatusHistoryInline]
    list_editable = ('status',)

    def save_model(self, request, obj, form, change):
        if change and 'status' in form.changed_data:
            OrderStatusHistory.objects.create(
                order=obj, status=obj.status, changed_by=request.user
            )
        super().save_model(request, obj, form, change)


admin.site.register(Order, OrderAdmin)
