from django.db import models

class ForexRate(models.Model):
    """
    Stores live and historical forex rates.
    """
    base_currency = models.CharField(max_length=5)
    target_currency = models.CharField(max_length=5)
    rate = models.FloatField()
    updated_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "forex_rate"
        unique_together = ('base_currency', 'target_currency', 'updated_at')
        ordering = ['-updated_at']

    def __str__(self):
        return f"{self.base_currency}/{self.target_currency}: {self.rate}"


class Forecast(models.Model):
    """
    Stores forecasted rates from trained models.
    """
    base_currency = models.CharField(max_length=5)
    target_currency = models.CharField(max_length=5)
    predicted_rate = models.FloatField()
    forecast_date = models.DateField()
    model_type = models.CharField(max_length=10, choices=(("XGBoost", "XGBoost"), ("LSTM", "LSTM")))
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "forex_forecast"
        ordering = ['-forecast_date']

    def __str__(self):
        return f"{self.forecast_date}: {self.base_currency}/{self.target_currency} ({self.model_type}) -> {self.predicted_rate}"


class ModelMetadata(models.Model):
    """
    Optional table to store trained model details.
    """
    model_name = models.CharField(max_length=50)
    model_path = models.CharField(max_length=200)
    trained_on = models.DateTimeField(auto_now_add=True)
    rmse = models.FloatField(null=True, blank=True)

    class Meta:
        db_table = "model_metadata"
        ordering = ['-trained_on']

    def __str__(self):
        return f"{self.model_name} (RMSE: {self.rmse})"
