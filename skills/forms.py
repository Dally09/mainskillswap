from django import forms
from decimal import Decimal

from .models import Skill, Category


class SkillForm(forms.ModelForm):
    cash_price_kes = forms.DecimalField(
        max_digits=10,
        decimal_places=2,
        min_value=Decimal('0.00'),
        required=False,
        widget=forms.NumberInput(attrs={
            'placeholder': 'e.g. 500',
            'step': '0.01',
            'min': '0'
        })
    )

    credit_price = forms.IntegerField(
        min_value=0,
        required=False,
        widget=forms.NumberInput(attrs={
            'placeholder': 'e.g. 10',
            'min': '0'
        })
    )

    class Meta:
        model = Skill

        fields = [
            'title',
            'category',
            'description',
            'cash_price_kes',
            'credit_price',
            'duration_minutes',
        ]

        widgets = {

            'title': forms.TextInput(attrs={
                'placeholder': 'e.g. Python Programming'
            }),

            'category': forms.Select(),

            'description': forms.Textarea(attrs={
                'rows': 5,
                'placeholder': 'Describe what you will teach...'
            }),

            'duration_minutes': forms.Select(),
        }

        labels = {
            'title': 'Skill Name',
            'category': 'Skill Category',
            'description': 'Skill Description',
            'cash_price_kes': 'Cash Price (KES)',
            'credit_price': 'Price in Credits',
            'duration_minutes': 'Session Duration',
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields['category'].queryset = Category.objects.order_by(
            'name'
        )

    def clean(self):
        cleaned_data = super().clean()

        cash_price = (
            cleaned_data.get('cash_price_kes')
            if cleaned_data.get('cash_price_kes') is not None
            else Decimal('0.00')
        )

        credit_price = cleaned_data.get('credit_price') or 0

        if cash_price == 0 and credit_price == 0:
            raise forms.ValidationError(
                "Provide at least one payment option: "
                "cash or SkillSwap credits."
            )

        cleaned_data['cash_price_kes'] = cash_price
        cleaned_data['credit_price'] = credit_price

        return cleaned_data


class SkillSearchForm(forms.Form):
    PAYMENT_CHOICES = [
        ('', 'All payment methods'),
        ('cash', 'Cash (KES)'),
        ('credits', 'SkillSwap Credits'),
    ]

    SORT_CHOICES = [
        ('newest', 'Newest first'),
        ('price_low', 'Price: Low to High'),
        ('price_high', 'Price: High to Low'),
    ]

    q = forms.CharField(
        required=False,
        max_length=100,
        label='Search Skills'
    )

    category = forms.ModelChoiceField(
        queryset=Category.objects.none(),
        required=False,
        empty_label='All Categories'
    )

    payment_method = forms.ChoiceField(
        choices=PAYMENT_CHOICES,
        required=False
    )

    min_price = forms.DecimalField(
        required=False,
        min_value=Decimal('0'),
        label='Minimum Price'
    )

    max_price = forms.DecimalField(
        required=False,
        min_value=Decimal('0'),
        label='Maximum Price'
    )

    sort = forms.ChoiceField(
        choices=SORT_CHOICES,
        required=False,
        initial='newest'
    )

    def __init__(self, *args, **kwargs):

        super().__init__(*args, **kwargs)

        self.fields['category'].queryset = (
            Category.objects.order_by('name')
        )

    def clean(self):

        cleaned_data = super().clean()

        payment_method = cleaned_data.get('payment_method')
        min_price = cleaned_data.get('min_price')
        max_price = cleaned_data.get('max_price')
        sort = cleaned_data.get('sort')

        if (
                (min_price is not None or max_price is not None
                 or sort in ['price_low', 'price_high'])
                and payment_method not in ['cash', 'credits']
        ):
            self.add_error(
                'payment_method',
                'Select a payment method before filtering or sorting by price.'
            )

        if (
                min_price is not None
                and max_price is not None
                and min_price > max_price
        ):
            self.add_error(
                'max_price',
                'Maximum price cannot be lower than minimum price.'
            )

        if payment_method == 'credits':

            for field_name in ['min_price', 'max_price']:

                price = cleaned_data.get(field_name)

                if (
                        price is not None
                        and price != price.to_integral_value()
                ):
                    self.add_error(
                        field_name,
                        'Credit prices must be whole numbers.'
                    )

        return cleaned_data
