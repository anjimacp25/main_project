from django.contrib import admin
from .models import (
    Farmer, SoilParameters, EnvironmentalData, Crop,
    CropRecommendation, PestControl, IrrigationSchedule,
    Fertilizer, DiseaseReport
)


@admin.register(Farmer)
class FarmerAdmin(admin.ModelAdmin):
    list_display = ['user', 'farm_name', 'location', 'farm_size_hectares']
    search_fields = ['farm_name', 'location', 'user__username']
    list_filter = ['created_at']


@admin.register(SoilParameters)
class SoilParametersAdmin(admin.ModelAdmin):
    list_display = ['farmer', 'soil_type', 'ph_level', 'updated_at']
    search_fields = ['farmer__farm_name']
    list_filter = ['soil_type', 'updated_at']


@admin.register(EnvironmentalData)
class EnvironmentalDataAdmin(admin.ModelAdmin):
    list_display = ['farmer', 'temperature_celsius', 'humidity_percentage', 'season', 'recorded_date']
    search_fields = ['farmer__farm_name']
    list_filter = ['season', 'recorded_date']


@admin.register(Crop)
class CropAdmin(admin.ModelAdmin):
    list_display = ['name', 'growing_period_days', 'water_requirements_mm']
    search_fields = ['name']
    list_filter = ['growing_period_days']


@admin.register(CropRecommendation)
class CropRecommendationAdmin(admin.ModelAdmin):
    list_display = ['farmer', 'crop', 'recommendation_score', 'recommended_date']
    search_fields = ['farmer__farm_name', 'crop__name']
    list_filter = ['recommendation_score', 'recommended_date']


@admin.register(PestControl)
class PestControlAdmin(admin.ModelAdmin):
    list_display = ['pest_name', 'crop', 'pest_type', 'severity_level']
    search_fields = ['pest_name', 'crop__name']
    list_filter = ['pest_type', 'severity_level']


@admin.register(IrrigationSchedule)
class IrrigationScheduleAdmin(admin.ModelAdmin):
    list_display = ['crop', 'farmer', 'irrigation_frequency_days', 'schedule_date']
    search_fields = ['crop__name', 'farmer__farm_name']
    list_filter = ['irrigation_frequency_days', 'schedule_date']


@admin.register(Fertilizer)
class FertilizerAdmin(admin.ModelAdmin):
    list_display = ['name', 'nitrogen_content', 'phosphorus_content', 'potassium_content']
    search_fields = ['name']


@admin.register(DiseaseReport)
class DiseaseReportAdmin(admin.ModelAdmin):
    list_display = ['farmer', 'crop', 'predicted_disease', 'confidence_score', 'status', 'diagnosis_date']
    search_fields = ['farmer__farm_name', 'predicted_disease']
    list_filter = ['status', 'diagnosis_date', 'predicted_disease']

