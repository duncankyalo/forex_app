from django import forms


CURRENCY_CHOICES = [
    ('USD', 'US Dollar'),
    ('EUR', 'Euro'),
    ('GBP', 'British Pound'),
    ('JPY', 'Japanese Yen'),
    ('KES', 'Kenyan Shilling'),
    ('CHF', 'Swiss Franc'),
    ('CAD', 'Canadian Dollar'),
    ('AUD', 'Australian Dollar'),
]


class ForexSelectionForm(forms.Form):
    base_currency = forms.ChoiceField(
        choices=CURRENCY_CHOICES,
        label="Base Currency",
        widget=forms.Select(attrs={'class': 'form-control'})
    )

    target_currency = forms.ChoiceField(
        choices=CURRENCY_CHOICES,
        label="Target Currency",
        widget=forms.Select(attrs={'class': 'form-control'})
    )

    start_date = forms.DateField(
        label="Start Date",
        widget=forms.DateInput(attrs={'type': 'date', 'class': 'form-control'})
    )

    end_date = forms.DateField(
        label="End Date",
        widget=forms.DateInput(attrs={'type': 'date', 'class': 'form-control'})
    )


class ForecastForm(forms.Form):
    days_ahead = forms.IntegerField(
        label="Days to Forecast",
        min_value=1,
        max_value=30,
        widget=forms.NumberInput(attrs={'class': 'form-control'})
    )
