from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm

from .models import Category, Order, Product

User = get_user_model()


class StyledFormMixin:
    """Apply the storefront design system to every widget."""

    def _style(self):
        for field in self.fields.values():
            widget = field.widget
            if isinstance(widget, forms.CheckboxInput):
                widget.attrs.setdefault("class", "checkbox-input")
                continue
            existing = widget.attrs.get("class", "")
            widget.attrs["class"] = f"field-input {existing}".strip()
            if field.required:
                widget.attrs.setdefault("aria-required", "true")
            if isinstance(widget, forms.Textarea):
                widget.attrs.setdefault("rows", 4)


class CheckoutForm(StyledFormMixin, forms.Form):
    full_name = forms.CharField(max_length=120, label="Full name")
    email = forms.EmailField(label="Email address")
    phone = forms.CharField(max_length=30, label="Phone number")
    address = forms.CharField(
        widget=forms.Textarea(attrs={"rows": 3}),
        label="Delivery address",
    )
    notes = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={"rows": 2}),
        label="Additional instructions",
        help_text="Optional delivery notes, landmarks or preferred times.",
    )

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        if user and user.is_authenticated:
            profile = getattr(user, "store_profile", None)
            self.fields["full_name"].initial = (
                user.get_full_name() or user.get_username()
            )
            self.fields["email"].initial = user.email
            if profile:
                self.fields["phone"].initial = profile.phone
                self.fields["address"].initial = profile.address
        self._style()


class RegisterForm(StyledFormMixin, UserCreationForm):
    email = forms.EmailField(required=True, label="Email address")
    first_name = forms.CharField(max_length=60, required=False, label="First name")
    last_name = forms.CharField(max_length=60, required=False, label="Last name")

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
                "An account with this email already exists. Try signing in."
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


class StoreLoginForm(StyledFormMixin, AuthenticationForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["username"].label = "Username"
        self._style()


class ProfileForm(StyledFormMixin, forms.ModelForm):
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
            self.fields["phone"] = forms.CharField(
                max_length=30, required=False, label="Phone number",
                initial=self.profile.phone,
            )
            self.fields["address"] = forms.CharField(
                max_length=255, required=False, label="Delivery address",
                initial=self.profile.address,
            )
            self.fields["city"] = forms.CharField(
                max_length=80, required=False, label="City",
                initial=self.profile.city,
            )
        self._style()

    def save(self, commit=True):
        user = super().save(commit=commit)
        if self.profile:
            self.profile.phone = self.cleaned_data.get("phone", "")
            self.profile.address = self.cleaned_data.get("address", "")
            self.profile.city = self.cleaned_data.get("city", "")
            if commit:
                self.profile.save()
        return user


class DashboardProductForm(StyledFormMixin, forms.ModelForm):
    class Meta:
        model = Product
        fields = (
            "name", "category", "sku", "short_description", "description",
            "price", "compare_at_price", "stock", "cover_image",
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
        compare = cleaned.get("compare_at_price")
        if price is not None and price <= 0:
            self.add_error("price", "Price must be greater than zero.")
        if compare is not None and price is not None and compare < price:
            self.add_error(
                "compare_at_price",
                "The original price cannot be lower than the selling price.",
            )
        return cleaned


class DashboardCategoryForm(StyledFormMixin, forms.ModelForm):
    class Meta:
        model = Category
        fields = ("name", "description", "image", "display_order", "is_active")
        widgets = {"description": forms.Textarea(attrs={"rows": 3})}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._style()


class OrderStatusForm(StyledFormMixin, forms.ModelForm):
    class Meta:
        model = Order
        fields = ("status",)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._style()
