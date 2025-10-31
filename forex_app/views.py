from django.shortcuts import render
from django.http import JsonResponse
from .models import ForexRate, Forecast
from scripts.data_loader import fetch_forex_data
from scripts.train_model import compare_models
from scripts.evaluate import compare_saved_models
from datetime import datetime, timedelta

# Home page
def index(request):
    return render(request, 'index.html')

# Dashboard page showing latest rates and model comparison
def dashboard(request):
    latest_rates = ForexRate.objects.order_by('-updated_at')[:10]

    # Compare models (adjust currencies as needed)
    model_comparison = compare_models(base='USD', target='EUR')

    context = {
        'latest_rates': latest_rates,
        'model_comparison': model_comparison
    }
    return render(request, 'dashboard.html', context)

# Results page showing forecasts
def results(request):
    forecasts = Forecast.objects.order_by('-forecast_date')[:20]
    context = {
        'forecasts': forecasts
    }
    return render(request, 'results.html', context)

# Live API endpoint for latest forex rates
def live(request):
    base = request.GET.get('base', 'USD')
    target = request.GET.get('target', 'EUR')

    rates = fetch_forex_data(base_currency=base, target_currencies=[target])

    # Ensure rate is valid
    rate_value = rates.get(target) if rates else None
    if rate_value is None:
        from forex_app.models import ForexRate
        last_record = ForexRate.objects.filter(base_currency=base, target_currency=target).order_by('-updated_at').first()
        rate_value = last_record.rate if last_record else 0

    data = {
        'base': base,
        'target': target,
        'rate': rate_value,
        'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    }

    return JsonResponse(data)


# Historical chart data endpoint
def historical_chart(request):
    base = request.GET.get('base', 'USD')
    target = request.GET.get('target', 'EUR')
    days = int(request.GET.get('days', 30))

    end_date = datetime.now().date()
    start_date = end_date - timedelta(days=days)

    historical_data = ForexRate.objects.filter(
        base_currency=base,
        target_currency=target,
        updated_at__date__range=[start_date, end_date]
    ).order_by('updated_at')

    chart_data = [
        {'date': rate.updated_at.strftime('%Y-%m-%d'), 'rate': rate.rate}
        for rate in historical_data
    ]

    return JsonResponse(chart_data, safe=False)
