from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from .forms import ProductForm
from .ai_services import enrich_product_details
from .models import Product  

def add_product(request):
    """
    Handles rendering the product form and saving product details.
    If description or price are left empty, it uses AI to fill them in.
    """
    if request.method == 'POST':
        form = ProductForm(request.POST)

        if form.is_valid():
            product = form.save(commit=False)

            needs_description = not product.description or not product.description.strip()
            needs_price = product.price is None

            if needs_description or needs_price:
                try:
                    # FIXED: Changed user_description to user_desc
                    ai_data = enrich_product_details(
                        name=product.name,
                        category=product.category,
                        user_desc=product.description or "",
                        user_price=float(product.price) if product.price else None
                    )

                    if needs_description:
                        product.description = ai_data['description']

                    if needs_price:
                        product.price = ai_data['price']

                    messages.success(request, "Product added and enhanced with AI successfully!")

                except Exception as e:
                    messages.warning(request, f"Product saved, but AI enrichment failed: {str(e)}")

            else:
                messages.success(request, "Product saved successfully!")

            product.save()

            return redirect('add_product')

    else:
        form = ProductForm()

    return render(request, 'store/add_product.html', {'form': form})


def product_list(request):
    """
    Fetches all products from SQLite database (newest first)
    and passes them to the template.
    """
    products = Product.objects.all().order_by('-created_at')
    return render(request, 'store/product_list.html', {'products': products})


def delete_product(request, pk):
    """
    Deletes a specific product by its Primary Key (pk)
    and redirects back to the product list.
    """
    product = get_object_or_404(Product, pk=pk)
    product_name = product.name
    product.delete()
    messages.success(request, f"'{product_name}' was deleted successfully!")
    return redirect('product_list')