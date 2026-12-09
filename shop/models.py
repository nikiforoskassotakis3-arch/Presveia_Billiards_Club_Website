from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models


class Category(models.Model):
    name = models.CharField(max_length=100)
    # Readable, unique name for the URL, e.g. "break-cues"
    slug = models.SlugField(max_length=200, unique=True)
    # Points to another Category. Empty (null) = top-level category.
    parent = models.ForeignKey(
        "self", null=True, blank=True,
        on_delete=models.CASCADE, related_name="children",
    )

    class Meta:
        verbose_name_plural = "categories"   # admin shows "categories", not "categorys"

    def __str__(self):
        return self.name


class Item(models.Model):
    """One product in the pro shop."""
    category = models.ForeignKey(
        Category, on_delete=models.PROTECT, related_name="items",
    )
    name = models.CharField(max_length=200)
    # Readable, unique name for the URL, e.g. "k2-pool-cue"
    slug = models.SlugField(max_length=200, unique=True)
    brand = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    price = models.DecimalField(max_digits=8, decimal_places=2)
    image = models.ImageField(upload_to="items/", blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name


class ItemView(models.Model):
    """One visit to an item page."""
    item = models.ForeignKey(Item, on_delete=models.CASCADE, related_name="views")
    # Empty for visitors who are not logged in
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL,
    )
    viewed_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.item} at {self.viewed_at:%d/%m/%Y %H:%M}"


class SearchTerm(models.Model):
    """One search made in the shop."""
    term = models.CharField(max_length=200)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL,
    )
    results = models.PositiveIntegerField(default=0)   # how many items were found
    searched_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.term


class Order(models.Model):
    """One order, made at checkout from the session cart."""
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="orders",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    total = models.DecimalField(max_digits=10, decimal_places=2, default=0)

    class Meta:
        ordering = ["-created_at"]   # newest order first

    def __str__(self):
        return f"Order #{self.id} by {self.user}"


class OrderItem(models.Model):
    """One line of an order: which item, how many, at what price."""
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="lines")
    # SET_NULL: if the item is deleted from the shop later, the old order is kept
    item = models.ForeignKey(Item, null=True, blank=True, on_delete=models.SET_NULL)
    # Copies of the name and price at the moment of buying,
    # so a later price change does not change old orders
    name = models.CharField(max_length=200)
    price = models.DecimalField(max_digits=8, decimal_places=2)
    quantity = models.PositiveIntegerField(default=1)

    def line_total(self):
        return self.price * self.quantity

    def __str__(self):
        return f"{self.quantity} x {self.name}"


class Rating(models.Model):
    """A user's 1-5 star rating of an item (one per user per item)."""
    item = models.ForeignKey(Item, on_delete=models.CASCADE, related_name="ratings")
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    # Validators: the score must be between 1 and 5
    score = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)],
    )
    rated_at = models.DateTimeField(auto_now=True)   # auto_now = updated on every save

    class Meta:
        # The database itself refuses a second rating by the same user for the same item
        constraints = [
            models.UniqueConstraint(fields=["user", "item"], name="one_rating_per_user_per_item"),
        ]

    def __str__(self):
        return f"{self.user} gave {self.item} {self.score}/5"


class Tournament(models.Model):
    """A club tournament that members can sign up for."""
    name = models.CharField(max_length=200)
    date = models.DateTimeField()
    entry_fee = models.DecimalField(max_digits=6, decimal_places=2, default=0)
    max_players = models.PositiveIntegerField(default=16)
    description = models.TextField(blank=True)

    class Meta:
        ordering = ["date"]   # soonest first

    def __str__(self):
        return self.name


class TournamentEntry(models.Model):
    """One user signed up for one tournament."""
    tournament = models.ForeignKey(Tournament, on_delete=models.CASCADE, related_name="entries")
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="tournament_entries",
    )
    joined_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        # The database refuses a second sign-up by the same user for the same tournament
        constraints = [
            models.UniqueConstraint(fields=["user", "tournament"], name="one_entry_per_user_per_tournament"),
        ]

    def __str__(self):
        return f"{self.user} in {self.tournament}"
