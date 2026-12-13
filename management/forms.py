# add/edit/delete items with images, categories and users
from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from django.utils import timezone

from accounts.roles import role_code
from shop.models import Category, Item, Tournament

ROLE_CHOICES = [("user", "User"), ("power", "Power User"), ("admin", "Admin")]


def add_bootstrap(form):
    for field in form.fields.values():
        if isinstance(field.widget, forms.Select):
            field.widget.attrs["class"] = "form-select"
        else:
            field.widget.attrs["class"] = "form-control"


class ItemForm(forms.ModelForm):
    class Meta:
        model = Item
        fields = ("category", "name", "brand", "description", "price", "image")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        add_bootstrap(self)

    def clean_price(self):
        price = self.cleaned_data["price"]
        if price < 0:
            raise forms.ValidationError("The price cannot be negative.")
        return price


class CategoryForm(forms.ModelForm):
    class Meta:
        model = Category
        fields = ("name", "parent")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        parents = Category.objects.filter(parent__isnull=True).order_by("name")
        if self.instance.pk:
            parents = parents.exclude(pk=self.instance.pk)
        self.fields["parent"].queryset = parents
        self.fields["parent"].label = "Parent category (empty = top-level)"
        add_bootstrap(self)


def check_email_free(email, user_id=None):
    email = email.lower()
    if User.objects.filter(email__iexact=email).exclude(pk=user_id).exists():
        raise forms.ValidationError("An account with this email already exists.")
    return email


class UserCreateForm(UserCreationForm):
    role = forms.ChoiceField(choices=ROLE_CHOICES)

    class Meta:
        model = User
        fields = ("username", "email", "first_name", "last_name")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["email"].required = True
        add_bootstrap(self)

    def clean_email(self):
        return check_email_free(self.cleaned_data["email"])


class UserEditForm(forms.ModelForm):
    role = forms.ChoiceField(choices=ROLE_CHOICES)

    class Meta:
        model = User
        fields = ("username", "email", "first_name", "last_name")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["role"].initial = role_code(self.instance)
        self.fields["email"].required = True
        add_bootstrap(self)

    def clean_email(self):
        return check_email_free(self.cleaned_data["email"], self.instance.pk)


class TournamentForm(forms.ModelForm):
    class Meta:
        model = Tournament
        fields = ("name", "date", "entry_fee", "max_players", "description")
        # type="datetime-local" shows the browser's date + time picker
        widgets = {"date": forms.DateTimeInput(attrs={"type": "datetime-local"}, format="%Y-%m-%dT%H:%M")}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # min = now, so the picker greys out past dates
        self.fields["date"].widget.attrs["min"] = timezone.localtime().strftime("%Y-%m-%dT%H:%M")
        add_bootstrap(self)

    def clean_date(self):
        # Checked on the server too, because the picker alone can be bypassed
        date = self.cleaned_data["date"]
        if date < timezone.now():
            raise forms.ValidationError("The tournament date must be in the future.")
        return date
