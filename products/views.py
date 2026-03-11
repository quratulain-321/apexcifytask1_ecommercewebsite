from django.shortcuts import render, get_object_or_404, redirect
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView, TemplateView
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.contrib import messages
from django.urls import reverse_lazy
from django.db.models import Q

from .models import Product, Category, ProductImage
from .forms import ProductForm, ProductImageFormSet
from reviews.forms import ReviewForm


class HomeView(TemplateView):
    template_name = 'home.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['featured_products'] = Product.objects.filter(
            is_active=True, is_featured=True
        ).select_related('vendor', 'category').prefetch_related('images')[:8]
        context['latest_products'] = Product.objects.filter(
            is_active=True
        ).select_related('vendor', 'category').prefetch_related('images')[:8]
        context['categories'] = Category.objects.filter(is_active=True, parent=None)[:6]
        return context


class ProductListView(ListView):
    model = Product
    template_name = 'products/product_list.html'
    context_object_name = 'products'
    paginate_by = 12

    def get_queryset(self):
        qs = Product.objects.filter(is_active=True).select_related(
            'vendor', 'category'
        ).prefetch_related('images')

        category = self.request.GET.get('category')
        if category:
            qs = qs.filter(category__slug=category)

        min_price = self.request.GET.get('min_price')
        max_price = self.request.GET.get('max_price')
        if min_price:
            qs = qs.filter(price__gte=min_price)
        if max_price:
            qs = qs.filter(price__lte=max_price)

        sort = self.request.GET.get('sort')
        if sort == 'price_low':
            qs = qs.order_by('price')
        elif sort == 'price_high':
            qs = qs.order_by('-price')
        elif sort == 'newest':
            qs = qs.order_by('-created_at')
        elif sort == 'name':
            qs = qs.order_by('name')

        return qs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['categories'] = Category.objects.filter(is_active=True)
        context['current_category'] = self.request.GET.get('category', '')
        context['current_sort'] = self.request.GET.get('sort', '')
        context['min_price'] = self.request.GET.get('min_price', '')
        context['max_price'] = self.request.GET.get('max_price', '')
        return context


class ProductSearchView(ListView):
    model = Product
    template_name = 'products/product_list.html'
    context_object_name = 'products'
    paginate_by = 12

    def get_queryset(self):
        query = self.request.GET.get('q', '')
        if query:
            return Product.objects.filter(
                Q(name__icontains=query) | Q(description__icontains=query),
                is_active=True
            ).select_related('vendor', 'category').prefetch_related('images')
        return Product.objects.none()

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['search_query'] = self.request.GET.get('q', '')
        context['categories'] = Category.objects.filter(is_active=True)
        return context


class CategoryProductListView(ListView):
    model = Product
    template_name = 'products/product_list.html'
    context_object_name = 'products'
    paginate_by = 12

    def get_queryset(self):
        self.category = get_object_or_404(Category, slug=self.kwargs['slug'], is_active=True)
        return Product.objects.filter(
            category=self.category, is_active=True
        ).select_related('vendor', 'category').prefetch_related('images')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['current_category_obj'] = self.category
        context['categories'] = Category.objects.filter(is_active=True)
        return context


class ProductDetailView(DetailView):
    model = Product
    template_name = 'products/product_detail.html'
    context_object_name = 'product'

    def get_queryset(self):
        return Product.objects.filter(is_active=True).select_related(
            'vendor', 'category'
        ).prefetch_related('images', 'reviews__user')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['review_form'] = ReviewForm()
        context['reviews'] = self.object.reviews.filter(is_approved=True).select_related('user')
        context['related_products'] = Product.objects.filter(
            category=self.object.category, is_active=True
        ).exclude(pk=self.object.pk).prefetch_related('images')[:4]
        if self.request.user.is_authenticated:
            context['user_has_reviewed'] = self.object.reviews.filter(
                user=self.request.user
            ).exists()
        return context


class VendorRequiredMixin(LoginRequiredMixin, UserPassesTestMixin):
    def test_func(self):
        return self.request.user.is_vendor


class VendorProductListView(VendorRequiredMixin, ListView):
    model = Product
    template_name = 'products/vendor_product_list.html'
    context_object_name = 'products'
    paginate_by = 20

    def get_queryset(self):
        return Product.objects.filter(vendor=self.request.user).prefetch_related('images')


class ProductCreateView(VendorRequiredMixin, CreateView):
    model = Product
    form_class = ProductForm
    template_name = 'products/product_form.html'
    success_url = reverse_lazy('products:vendor_product_list')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        if self.request.POST:
            context['image_formset'] = ProductImageFormSet(self.request.POST, self.request.FILES)
        else:
            context['image_formset'] = ProductImageFormSet()
        context['form_title'] = 'Add New Product'
        return context

    def form_valid(self, form):
        context = self.get_context_data()
        image_formset = context['image_formset']

        form.instance.vendor = self.request.user
        self.object = form.save()

        if image_formset.is_valid():
            image_formset.instance = self.object
            image_formset.save()

        messages.success(self.request, 'Product created successfully!')
        return redirect(self.success_url)


class ProductUpdateView(VendorRequiredMixin, UpdateView):
    model = Product
    form_class = ProductForm
    template_name = 'products/product_form.html'
    success_url = reverse_lazy('products:vendor_product_list')

    def get_queryset(self):
        return Product.objects.filter(vendor=self.request.user)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        if self.request.POST:
            context['image_formset'] = ProductImageFormSet(
                self.request.POST, self.request.FILES, instance=self.object
            )
        else:
            context['image_formset'] = ProductImageFormSet(instance=self.object)
        context['form_title'] = 'Edit Product'
        return context

    def form_valid(self, form):
        context = self.get_context_data()
        image_formset = context['image_formset']

        self.object = form.save()

        if image_formset.is_valid():
            image_formset.save()

        messages.success(self.request, 'Product updated successfully!')
        return redirect(self.success_url)


class ProductDeleteView(VendorRequiredMixin, DeleteView):
    model = Product
    template_name = 'products/product_confirm_delete.html'
    success_url = reverse_lazy('products:vendor_product_list')

    def get_queryset(self):
        return Product.objects.filter(vendor=self.request.user)

    def form_valid(self, form):
        messages.success(self.request, 'Product deleted successfully!')
        return super().form_valid(form)
