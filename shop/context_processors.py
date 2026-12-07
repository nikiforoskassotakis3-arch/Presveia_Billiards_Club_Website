def cart_count(request):
    # Adds "cart_count" to EVERY template, like the roles one in accounts
    cart = request.session.get("cart", {})
    return {"cart_count": sum(cart.values())}   # total number of pieces
