from django.shortcuts import render, redirect
from django.contrib.auth import login, logout
from django.contrib.auth.views import LoginView
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.views.generic import CreateView, TemplateView, UpdateView
from django.contrib import messages
from django.urls import reverse_lazy
from django.db.models import Sum, Count

from .forms import CustomerRegistrationForm, VendorRegistrationForm, CustomLoginForm, UserProfileForm, VendorProfileForm
from .models import User, VendorProfile
from orders.models import Order


class RegisterView(CreateView):
    template_name = 'accounts/register.html'
    form_class = CustomerRegistrationForm
    success_url = reverse_lazy('products:home')

    def form_valid(self, form):
        user = form.save()
        login(self.request, user, backend='django.contrib.auth.backends.ModelBackend')
        messages.success(self.request, 'Account created successfully!')
        return redirect(self.success_url)


class VendorRegisterView(CreateView):
    template_name = 'accounts/vendor_register.html'
    form_class = VendorRegistrationForm
    success_url = reverse_lazy('accounts:vendor_dashboard')

    def form_valid(self, form):
        user = form.save()
        login(self.request, user, backend='django.contrib.auth.backends.ModelBackend')
        messages.success(self.request, 'Vendor account created! Awaiting approval.')
        return redirect(self.success_url)


class CustomLoginView(LoginView):
    template_name = 'accounts/login.html'
    authentication_form = CustomLoginForm

    def get_success_url(self):
        user = self.request.user
        if user.is_vendor:
            return reverse_lazy('accounts:vendor_dashboard')
        return reverse_lazy('products:home')


def custom_logout(request):
    logout(request)
    messages.success(request, 'You have been logged out.')
    return redirect('products:home')


class ProfileView(LoginRequiredMixin, TemplateView):
    template_name = 'accounts/profile.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user
        context['orders'] = Order.objects.filter(user=user)[:5]
        if user.is_vendor:
            try:
                context['vendor_profile'] = user.vendor_profile
            except VendorProfile.DoesNotExist:
                pass
        return context


class ProfileUpdateView(LoginRequiredMixin, UpdateView):
    template_name = 'accounts/profile_edit.html'
    form_class = UserProfileForm
    success_url = reverse_lazy('accounts:profile')

    def get_object(self):
        return self.request.user

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        if self.request.user.is_vendor:
            try:
                profile = self.request.user.vendor_profile
                context['vendor_form'] = VendorProfileForm(instance=profile)
            except VendorProfile.DoesNotExist:
                pass
        return context

    def form_valid(self, form):
        response = super().form_valid(form)
        if self.request.user.is_vendor:
            try:
                profile = self.request.user.vendor_profile
                vendor_form = VendorProfileForm(self.request.POST, self.request.FILES, instance=profile)
                if vendor_form.is_valid():
                    vendor_form.save()
            except VendorProfile.DoesNotExist:
                pass
        messages.success(self.request, 'Profile updated successfully!')
        return response


class VendorRequiredMixin(LoginRequiredMixin, UserPassesTestMixin):
    def test_func(self):
        return self.request.user.is_vendor


class VendorDashboardView(VendorRequiredMixin, TemplateView):
    template_name = 'accounts/vendor_dashboard.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user

        try:
            context['vendor_profile'] = user.vendor_profile
        except VendorProfile.DoesNotExist:
            context['vendor_profile'] = None

        products = user.products.all()
        context['total_products'] = products.count()
        context['active_products'] = products.filter(is_active=True).count()
        context['recent_products'] = products[:5]

        from orders.models import OrderItem
        vendor_order_items = OrderItem.objects.filter(vendor=user)
        vendor_orders = Order.objects.filter(
            items__vendor=user
        ).distinct()
        context['total_orders'] = vendor_orders.count()
        context['pending_orders'] = vendor_orders.filter(status='pending').count()
        context['recent_orders'] = vendor_orders[:5]

        revenue = vendor_order_items.aggregate(
            total=Sum('product_price')
        )['total'] or 0
        context['total_revenue'] = revenue

        return context
