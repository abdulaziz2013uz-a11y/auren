from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm

from .models import Category, ContactMessage, NewsletterSubscriber, Order, Product

User = get_user_model()


class LuxoraFormMixin:
    """Apply the LUXORA design system to form widgets."""

    def _style(self):
        for field in self.fields.values():
            widget = field.widget
            if isinstance(widget, forms.CheckboxInput):
                widget.attrs.setdefault("class", "lux-checkbox")
                continue
            existing = widget.attrs.get("class", "")
            widget.attrs["class"] = f"lux-field {existing}".strip()
            if isinstance(widget, forms.Select):
                widget.attrs["class"] = f"lux-field lux-select {existing}".strip()
            if field.required:
                widget.attrs.setdefault("aria-required", "true")
            if isinstance(widget, forms.Textarea):
                widget.attrs.setdefault("rows", 4)


class CheckoutForm(LuxoraFormMixin, forms.Form):
    full_name = forms.CharField(max_length=120, label="Full name")
    email = forms.EmailField(label="Email address")
    phone = forms.CharField(max_length=30, label="Phone number")
    city = forms.CharField(max_length=80, label="City")
    address = forms.CharField(
        widget=forms.Textarea(attrs={"rows": 3}), label="Delivery address"
    )
    notes = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={"rows": 2}),
        label="Additional notes",
        help_text="Optional delivery instructions, landmarks or preferred time.",
    )

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        if user and user.is_authenticated:
            profile = getattr(user, "luxora_profile", None)
            self.fields["full_name"].initial = (
                user.get_full_name() or user.get_username()
            )
            self.fields["email"].initial = user.email
            if profile:
                self.fields["phone"].initial = profile.phone
                self.fields["address"].initial = profile.address
                self.fields["city"].initial = profile.city
        self._style()


class RegisterForm(LuxoraFormMixin, UserCreationForm):
    first_name = forms.CharField(max_length=60, required=False, label="First name")
    last_name = forms.CharField(max_length=60, required=False, label="Last name")
    email = forms.EmailField(required=True, label="Email address")

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ("username", "first_name", "last_name", "email")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._style()

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError(
                "An account with this email already exists. Please sign in."
            )
        return email

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data["email"]
        user.first_name = self.cleaned_data.get("first_name", "")
        user.last_name = self.cleaned_data.get("last_name", "")
        if commit:
            user.save()
        return user


class LuxoraLoginForm(LuxoraFormMixin, AuthenticationForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["username"].label = "Username"
        self.fields["username"].widget.attrs["placeholder"] = "Your username"
        self.fields["password"].widget.attrs["placeholder"] = "Your password"
        self._style()


class ProfileForm(LuxoraFormMixin, forms.ModelForm):
    first_name = forms.CharField(max_length=60, required=False, label="First name")
    last_name = forms.CharField(max_length=60, required=False, label="Last name")
    email = forms.EmailField(required=True, label="Email address")

    class Meta:
        model = User
        fields = ("first_name", "last_name", "email")

    def __init__(self, *args, **kwargs):
        self.profile = kwargs.pop("profile", None)
        super().__init__(*args, **kwargs)
        if self.profile:
            for name, label in (
                ("phone", "Phone number"),
                ("address", "Delivery address"),
                ("city", "City"),
            ):
                self.fields[name] = forms.CharField(
                    max_length=255,
                    required=False,
                    label=label,
                    initial=getattr(self.profile, name),
                )
        self._style()

    def save(self, commit=True):
        user = super().save(commit=commit)
        if self.profile:
            for name in ("phone", "address", "city"):
                setattr(self.profile, name, self.cleaned_data.get(name, ""))
            if commit:
                self.profile.save()
        return user


class DashboardProductForm(LuxoraFormMixin, forms.ModelForm):
    class Meta:
        model = Product
        fields = (
            "name", "category", "sku", "brand", "short_description", "description",
            "price", "discount_price", "stock", "sizes", "colors", "cover_image",
            "is_active", "is_featured",
        )
        widgets = {
            "description": forms.Textarea(attrs={"rows": 6}),
            "short_description": forms.Textarea(attrs={"rows": 2}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._style()

    def clean(self):
        cleaned = super().clean()
        price = cleaned.get("price")
        discount = cleaned.get("discount_price")
        if discount is not None and price is not None and discount >= price:
            self.add_error(
                "discount_price",
                "The discount price must be lower than the regular price.",
            )
        return cleaned


class DashboardCategoryForm(LuxoraFormMixin, forms.ModelForm):
    class Meta:
        model = Category
        fields = ("name", "description", "image", "display_order", "is_active")
        widgets = {"description": forms.Textarea(attrs={"rows": 3})}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._style()


class OrderStatusForm(LuxoraFormMixin, forms.ModelForm):
    class Meta:
        model = Order
        fields = ("status",)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._style()


class NewsletterForm(forms.ModelForm):
    class Meta:
        model = NewsletterSubscriber
        fields = ("email",)
        widgets = {
            "email": forms.EmailInput(
                attrs={
                    "placeholder": "Your email address",
                    "class": "lux-field",
                    "aria-label": "Email address",
                }
            )
        }


class ContactForm(LuxoraFormMixin, forms.ModelForm):
    class Meta:
        model = ContactMessage
        fields = ("name", "email", "subject", "message")
        widgets = {"message": forms.Textarea(attrs={"rows": 5})}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._style()
