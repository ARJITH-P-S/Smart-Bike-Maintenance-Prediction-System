from django.db import models
from django.contrib.auth.models import User

# Bike Details Model
class BikeInfo(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    bike_model = models.CharField(max_length=100)
    current_km = models.IntegerField()
    purchase_date = models.DateField()
    email = models.EmailField()
    bike_image = models.ImageField(upload_to="bike_images/", null=True, blank=True)

    # Service details
    last_service_km = models.IntegerField(default=0)
    last_service_date = models.DateField(null=True, blank=True)

    # Default service intervals
    service_interval_km = models.IntegerField(default=3000)
    service_interval_days = models.IntegerField(default=90)

    def __str__(self):
        return f"{self.user} - {self.bike_model}"

# Fuel & Odo Details Model
class FuelLog(models.Model):
    bike = models.ForeignKey(BikeInfo, on_delete=models.CASCADE)
    date = models.DateField()
    odo = models.IntegerField()   # Odometer reading at fuel fill-up

    def __str__(self):
        return f"{self.date} - {self.odo} km"
