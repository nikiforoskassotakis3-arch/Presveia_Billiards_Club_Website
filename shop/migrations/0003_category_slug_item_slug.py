from django.db import migrations, models
from django.utils.text import slugify


def fill_slugs(apps, schema_editor):
    # Gives the rows that already exist a unique slug made from their name
    for model_name in ("Category", "Item"):
        Model = apps.get_model("shop", model_name)
        used = set()
        for obj in Model.objects.all():
            base = slugify(obj.name) or "item"
            slug = base
            number = 2
            while slug in used:
                slug = f"{base}-{number}"
                number += 1
            used.add(slug)
            obj.slug = slug
            obj.save(update_fields=["slug"])


class Migration(migrations.Migration):

    dependencies = [
        ('shop', '0002_item_image'),
    ]

    operations = [
        migrations.AddField(
            model_name='category',
            name='slug',
            field=models.SlugField(max_length=200, null=True),
        ),
        migrations.AddField(
            model_name='item',
            name='slug',
            field=models.SlugField(max_length=200, null=True),
        ),
        migrations.RunPython(fill_slugs, migrations.RunPython.noop),
        migrations.AlterField(
            model_name='category',
            name='slug',
            field=models.SlugField(max_length=200, unique=True),
        ),
        migrations.AlterField(
            model_name='item',
            name='slug',
            field=models.SlugField(max_length=200, unique=True),
        ),
    ]
