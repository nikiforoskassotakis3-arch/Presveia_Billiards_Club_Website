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
