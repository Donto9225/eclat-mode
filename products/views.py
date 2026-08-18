from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render

from .models import Category, Product, Review, Wishlist


def product_list(request):

    products = Product.objects.all().order_by('-created_at')
    categories = Category.objects.all()

    query = request.GET.get('q')
    if query:
        products = products.filter(
            Q(name__icontains=query) | Q(description__icontains=query)
        )

    in_stock_only = request.GET.get('in_stock')
    if in_stock_only:
        products = products.filter(stock__gt=0)

    sort = request.GET.get('sort')
    if sort == 'price_asc':
        products = products.order_by('price')
    elif sort == 'price_desc':
        products = products.order_by('-price')
    elif sort == 'recent':
        products = products.order_by('-created_at')

    paginator = Paginator(products, 12)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    return render(
        request,
        'products/product_list.html',
        {
            'page_obj': page_obj,
            'categories': categories,
            'query': query or '',
            'in_stock_only': in_stock_only or '',
            'sort': sort or '',
        }
    )


def product_detail(request, product_id):
    product = get_object_or_404(
        Product,
        id=product_id
    )

    return render(
        request,
        'products/product_detail.html',
        {'product': product}
    )


def product_by_category(request, category_id):

    category = get_object_or_404(
        Category,
        id=category_id
    )

    products = Product.objects.filter(category=category).order_by('-created_at')

    categories = Category.objects.all()

    products = Product.objects.filter(category=category).order_by('-created_at')
    paginator = Paginator(products, 12)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    return render(
        request,
        'products/product_list.html',
        {
            'page_obj': page_obj,
            'category': category,
            'categories': categories,
            'query': '',
        }
    )


def signup(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('product_list')
    else:
        form = UserCreationForm()
    return render(request, 'registration/signup.html', {'form': form})


@login_required
def wishlist_toggle(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    item, created = Wishlist.objects.get_or_create(user=request.user, product=product)
    if not created:
        item.delete()
    return redirect(request.META.get('HTTP_REFERER', 'product_list'))


@login_required
def wishlist_view(request):
    items = Wishlist.objects.filter(user=request.user).select_related('product')
    return render(request, 'products/wishlist.html', {'items': items})


@login_required
def add_review(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    if request.method == 'POST':
        rating = int(request.POST.get('rating', 5))
        comment = request.POST.get('comment', '')
        review, created = Review.objects.get_or_create(
            user=request.user, product=product,
            defaults={'rating': rating, 'comment': comment}
        )
        if not created:
            messages.info(request, "Tu as déjà laissé un avis sur ce produit.")
    return redirect('product_detail', product_id=product.id)