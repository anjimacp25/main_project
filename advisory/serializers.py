from rest_framework import serializers
from .models import (
    Farmer, SoilParameters, EnvironmentalData, Crop,
    CropRecommendation, PestControl, IrrigationSchedule,
    Fertilizer, DiseaseReport
)


class FarmerSerializer(serializers.ModelSerializer):
    class Meta:
        model = Farmer
        fields = ['id', 'user', 'farm_name', 'location', 'farm_size_hectares', 'phone', 'created_at']
        read_only_fields = ['created_at']


class SoilParametersSerializer(serializers.ModelSerializer):
    class Meta:
        model = SoilParameters
        fields = [
            'id', 'farmer', 'soil_type', 'ph_level', 'nitrogen_content',
            'phosphorus_content', 'potassium_content', 'organic_matter',
            'moisture_level', 'created_at', 'updated_at'
        ]
        read_only_fields = ['created_at', 'updated_at']


class EnvironmentalDataSerializer(serializers.ModelSerializer):
    class Meta:
        model = EnvironmentalData
        fields = [
            'id', 'farmer', 'temperature_celsius', 'humidity_percentage',
            'rainfall_mm', 'altitude_meters', 'sunlight_hours', 'wind_speed_kmh',
            'season', 'recorded_date', 'created_at'
        ]
        read_only_fields = ['created_at']


class CropSerializer(serializers.ModelSerializer):
    class Meta:
        model = Crop
        fields = [
            'id', 'name', 'description', 'ideal_temperature_min',
            'ideal_temperature_max', 'ideal_humidity_min', 'ideal_humidity_max',
            'ideal_ph_min', 'ideal_ph_max', 'growing_period_days',
            'water_requirements_mm', 'nitrogen_requirement',
            'phosphorus_requirement', 'potassium_requirement'
        ]


class CropRecommendationSerializer(serializers.ModelSerializer):
    crop_name = serializers.CharField(source='crop.name', read_only=True)
    
    class Meta:
        model = CropRecommendation
        fields = [
            'id', 'farmer', 'crop', 'crop_name', 'soil_data', 'environmental_data',
            'recommendation_score', 'recommended_fertilizer', 'reasoning', 'recommended_date'
        ]
        read_only_fields = ['recommended_date']


class PestControlSerializer(serializers.ModelSerializer):
    class Meta:
        model = PestControl
        fields = [
            'id', 'crop', 'pest_name', 'pest_type', 'symptoms',
            'organic_control', 'chemical_control', 'preventive_measures',
            'severity_level'
        ]


class IrrigationScheduleSerializer(serializers.ModelSerializer):
    class Meta:
        model = IrrigationSchedule
        fields = [
            'id', 'crop', 'farmer', 'soil_moisture_threshold',
            'irrigation_amount_mm', 'irrigation_frequency_days',
            'optimal_time', 'schedule_date', 'notes'
        ]


class FertilizerSerializer(serializers.ModelSerializer):
    class Meta:
        model = Fertilizer
        fields = ['id', 'name', 'description', 'nitrogen_content',
                  'phosphorus_content', 'potassium_content', 'suitable_crops']


class DiseaseReportSerializer(serializers.ModelSerializer):
    class Meta:
        model = DiseaseReport
        fields = [
            'id', 'farmer', 'crop', 'image', 'predicted_disease',
            'confidence_score', 'symptoms_observed', 'diagnosis_date', 'status'
        ]
        read_only_fields = ['predicted_disease', 'confidence_score', 'diagnosis_date', 'status']

