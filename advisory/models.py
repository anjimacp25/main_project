from django.db import models
from django.contrib.auth.models import User

class Farmer(models.Model):
    """Model for farmer profile information"""
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    farm_name = models.CharField(max_length=200)
    location = models.CharField(max_length=255)
    farm_size_hectares = models.FloatField()
    phone = models.CharField(max_length=20, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.user.username} - {self.farm_name}"


class SoilParameters(models.Model):
    """Model for soil parameters"""
    SOIL_TYPE_CHOICES = [
        ('clay', 'Clay'),
        ('loam', 'Loam'),
        ('sandy', 'Sandy'),
        ('silt', 'Silt'),
    ]
    
    farmer = models.ForeignKey(Farmer, on_delete=models.CASCADE, related_name='soil_parameters')
    soil_type = models.CharField(max_length=50, choices=SOIL_TYPE_CHOICES)
    ph_level = models.FloatField(help_text="Soil pH level (0-14)")
    nitrogen_content = models.FloatField(help_text="mg/kg")
    phosphorus_content = models.FloatField(help_text="mg/kg")
    potassium_content = models.FloatField(help_text="mg/kg")
    organic_matter = models.FloatField(help_text="Percentage (%)")
    moisture_level = models.FloatField(help_text="Percentage (%)")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name_plural = "Soil Parameters"

    def __str__(self):
        return f"Soil data for {self.farmer.farm_name}"


class EnvironmentalData(models.Model):
    """Model for environmental parameters"""
    farmer = models.ForeignKey(Farmer, on_delete=models.CASCADE, related_name='environmental_data')
    temperature_celsius = models.FloatField(help_text="Average temperature in Celsius")
    humidity_percentage = models.FloatField(help_text="Humidity percentage")
    rainfall_mm = models.FloatField(help_text="Rainfall in millimeters")
    altitude_meters = models.FloatField(help_text="Altitude in meters")
    sunlight_hours = models.FloatField(help_text="Daily sunlight hours")
    wind_speed_kmh = models.FloatField(help_text="Wind speed in km/h")
    season = models.CharField(
        max_length=50,
        choices=[('spring', 'Spring'), ('summer', 'Summer'), ('autumn', 'Autumn'), ('winter', 'Winter')]
    )
    recorded_date = models.DateField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name_plural = "Environmental Data"

    def __str__(self):
        return f"Environmental data for {self.farmer.farm_name} - {self.recorded_date}"


class Crop(models.Model):
    """Model for crop information"""
    name = models.CharField(max_length=200, unique=True)
    description = models.TextField()
    ideal_temperature_min = models.FloatField()
    ideal_temperature_max = models.FloatField()
    ideal_humidity_min = models.FloatField()
    ideal_humidity_max = models.FloatField()
    ideal_ph_min = models.FloatField()
    ideal_ph_max = models.FloatField()
    growing_period_days = models.IntegerField()
    water_requirements_mm = models.FloatField(help_text="Annual water requirement in mm")
    nitrogen_requirement = models.FloatField(help_text="kg/hectare")
    phosphorus_requirement = models.FloatField(help_text="kg/hectare")
    potassium_requirement = models.FloatField(help_text="kg/hectare")
    
    def __str__(self):
        return self.name


class CropRecommendation(models.Model):
    """Model for crop recommendations"""
    farmer = models.ForeignKey(Farmer, on_delete=models.CASCADE, related_name='crop_recommendations')
    crop = models.ForeignKey(Crop, on_delete=models.CASCADE)
    soil_data = models.ForeignKey(SoilParameters, on_delete=models.SET_NULL, null=True)
    environmental_data = models.ForeignKey(EnvironmentalData, on_delete=models.SET_NULL, null=True)
    recommendation_score = models.FloatField(help_text="Score 0-100 indicating suitability")
    recommended_fertilizer = models.ForeignKey('Fertilizer', on_delete=models.SET_NULL, null=True, blank=True)
    reasoning = models.TextField()
    recommended_date = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-recommendation_score']

    def __str__(self):
        return f"{self.crop.name} recommendation for {self.farmer.farm_name}"


class PestControl(models.Model):
    """Model for pest control recommendations"""
    PEST_TYPE_CHOICES = [
        ('insect', 'Insect'),
        ('disease', 'Disease'),
        ('weed', 'Weed'),
    ]
    
    crop = models.ForeignKey(Crop, on_delete=models.CASCADE, related_name='pest_controls')
    pest_name = models.CharField(max_length=200)
    pest_type = models.CharField(max_length=50, choices=PEST_TYPE_CHOICES)
    symptoms = models.TextField()
    organic_control = models.TextField(help_text="Organic pest control methods")
    chemical_control = models.TextField(help_text="Chemical pest control methods")
    preventive_measures = models.TextField()
    severity_level = models.CharField(
        max_length=50,
        choices=[('low', 'Low'), ('medium', 'Medium'), ('high', 'High')]
    )
    
    def __str__(self):
        return f"{self.pest_name} - {self.crop.name}"


class IrrigationSchedule(models.Model):
    """Model for irrigation recommendations"""
    crop = models.ForeignKey(Crop, on_delete=models.CASCADE, related_name='irrigation_schedules')
    farmer = models.ForeignKey(Farmer, on_delete=models.CASCADE, related_name='irrigation_schedules')
    soil_moisture_threshold = models.FloatField(help_text="Irrigation when moisture falls below this %")
    irrigation_amount_mm = models.FloatField(help_text="Amount of water per irrigation in mm")
    irrigation_frequency_days = models.IntegerField(help_text="Days between irrigations")
    optimal_time = models.CharField(max_length=50, choices=[('morning', 'Morning'), ('evening', 'Evening')])
    schedule_date = models.DateField()
    notes = models.TextField(blank=True)
    
    def __str__(self):
        return f"Irrigation schedule for {self.crop.name}"


class Fertilizer(models.Model):
    """Model for fertilizer information"""
    name = models.CharField(max_length=200)
    description = models.TextField()
    nitrogen_content = models.FloatField(help_text="Percentage (%)")
    phosphorus_content = models.FloatField(help_text="Percentage (%)")
    potassium_content = models.FloatField(help_text="Percentage (%)")
    suitable_crops = models.ManyToManyField(Crop, related_name='suitable_fertilizers')
    
    def __str__(self):
        return self.name


class DiseaseReport(models.Model):
    """Model for disease reporting and prediction"""
    farmer = models.ForeignKey(Farmer, on_delete=models.CASCADE, related_name='disease_reports')
    crop = models.ForeignKey(Crop, on_delete=models.CASCADE, null=True, blank=True)
    image = models.ImageField(upload_to='disease_reports/', null=True, blank=True)
    predicted_disease = models.CharField(max_length=200, blank=True)
    confidence_score = models.FloatField(null=True, blank=True)
    symptoms_observed = models.TextField(blank=True)
    diagnosis_date = models.DateTimeField(auto_now_add=True)
    status = models.CharField(
        max_length=50, 
        choices=[('pending', 'Pending'), ('analyzed', 'Analyzed'), ('resolved', 'Resolved')],
        default='pending'
    )
    
    def __str__(self):
        return f"Disease Report - {self.farmer.farm_name} - {self.diagnosis_date}"


class CropStage(models.Model):
    """Model for crop growth stages and daily advice"""
    crop = models.ForeignKey(Crop, on_delete=models.CASCADE, related_name='stages')
    stage_name = models.CharField(max_length=100)
    start_day = models.IntegerField(help_text="Day number when this stage starts (e.g., 1)")
    end_day = models.IntegerField(help_text="Day number when this stage ends (e.g., 20)")
    description = models.TextField()
    fertilizer_required = models.CharField(max_length=200, blank=True, help_text="Specific fertilizer for this stage")
    water_requirement = models.CharField(max_length=200, blank=True)
    image_url = models.CharField(max_length=255, blank=True, help_text="URL or path to reference image")
    
    class Meta:
        ordering = ['start_day']
        
    def __str__(self):
        return f"{self.crop.name} - {self.stage_name} (Day {self.start_day}-{self.end_day})"


class FarmerCrop(models.Model):
    """Model to track a farmer's active crop"""
    farmer = models.ForeignKey(Farmer, on_delete=models.CASCADE, related_name='my_crops')
    crop = models.ForeignKey(Crop, on_delete=models.CASCADE)
    start_date = models.DateField(help_text="Date when the crop was planted/sown")
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    @property
    def current_day(self):
        from django.utils import timezone
        delta = timezone.now().date() - self.start_date
        return delta.days + 1 # Day 1 is the start date
        
    def __str__(self):
        return f"{self.farmer.farm_name} - {self.crop.name}"

