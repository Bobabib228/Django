from django.contrib.auth.mixins import (
    LoginRequiredMixin,
    PermissionRequiredMixin,
    UserPassesTestMixin,
)
from django.shortcuts import render, get_object_or_404, redirect
from django.urls import reverse_lazy
from django.views import View

from .forms import ProductForm
from .models import Product
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView


from django.utils.decorators import method_decorator
from django.views.decorators.cache import cache_page

from .services import get_products_by_category, get_all_products

from django.core.cache import cache


class ProductListView(ListView):
    model = Product

    def get_queryset(self):
        return get_all_products()


@method_decorator(cache_page(60 * 15), name="dispatch")
class ProductDetailView(DetailView):
    model = Product



class ProductCreateView(LoginRequiredMixin, CreateView):
    model = Product
    form_class = ProductForm
    success_url = reverse_lazy('catalog:product_general')

    def form_valid(self, form):
        form.instance.owner = self.request.user
        response = super().form_valid(form)
        cache.delete("all_products")
        return response


class ProductUpdateView(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    model = Product
    form_class = ProductForm

    def get_success_url(self):
        return reverse_lazy(
            "catalog:product_detail",
            kwargs={"pk": self.object.pk},
        )

    def test_func(self):
        return self.get_object().owner == self.request.user

    def form_valid(self, form):
        response = super().form_valid(form)
        cache.delete("all_products")
        return response


class ProductDeleteView(LoginRequiredMixin, UserPassesTestMixin, DeleteView):
    model = Product
    success_url = reverse_lazy("catalog:product_general")

    def test_func(self):
        product = self.get_object()

        return (
            product.owner == self.request.user
            or self.request.user.has_perm("catalog.delete_product")
        )

    def delete(self, request, *args, **kwargs):
        response = super().delete(request, *args, **kwargs)
        cache.delete("all_products")
        return response


def contacts(request):
    return render(request, "catalog/contacts.html")


class ProductUnpublishView(LoginRequiredMixin, PermissionRequiredMixin, View):
    permission_required = "catalog.can_unpublish_product"

    def post(self, request, *args, **kwargs):
        product = get_object_or_404(Product, pk=kwargs["pk"])
        product.is_published = False
        product.save(update_fields=["is_published"])

        return redirect("catalog:product_general")

    def post(self, request, *args, **kwargs):
        product = get_object_or_404(Product, pk=kwargs["pk"])
        product.is_published = False
        product.save(update_fields=["is_published"])

        cache.delete("all_products")

        return redirect("catalog:product_general")


class ProductsByCategoryView(LoginRequiredMixin, ListView):
    model = Product
    template_name = "catalog/products_by_category.html"
    context_object_name = "products"

    def get_queryset(self):
        category_id = self.kwargs["category_id"]
        return get_products_by_category(category_id)



