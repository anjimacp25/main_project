"""
Management command to populate dummy data for the Agriculture Advisory System
"""
from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from advisory.models import (
    Farmer, Crop, SoilParameters, EnvironmentalData,
    CropRecommendation, PestControl, IrrigationSchedule
)
from datetime import date, timedelta


class Command(BaseCommand):
    help = 'Populate database with dummy data for testing'

    def handle(self, *args, **options):
        self.stdout.write(self.style.SUCCESS('Starting to populate dummy data...'))

        # Clear existing data
        self.stdout.write('Clearing existing data...')
        Farmer.objects.all().delete()
        User.objects.filter(username__startswith='farmer_').delete()
        Crop.objects.all().delete()
        PestControl.objects.all().delete()

        # Create sample users and farmers
        self.stdout.write('Creating farmers...')
        farmers = []
        for i in range(1, 4):
            user = User.objects.create_user(
                username=f'farmer_{i}',
                email=f'farmer{i}@example.com',
                password='password123',
                first_name=f'Farmer',
                last_name=f'{i}'
            )
            farmer = Farmer.objects.create(
                user=user,
                farm_name=f'Green Valley Farm {i}',
                location=f'District {i}, State',
                farm_size_hectares=10 + (i * 5),
                phone=f'9876543{1000 + i}'
            )
            farmers.append(farmer)
            self.stdout.write(f'  Created farmer: {farmer.farm_name}')

        # Create sample crops
        self.stdout.write('Creating crops...')
        crops_data = [
            {
                'name': 'Rice',
                'description': 'Staple cereal crop requiring warm, wet climate',
                'ideal_temperature_min': 20,
                'ideal_temperature_max': 35,
                'ideal_humidity_min': 60,
                'ideal_humidity_max': 95,
                'ideal_ph_min': 5.5,
                'ideal_ph_max': 7.5,
                'growing_period_days': 120,
                'water_requirements_mm': 1200,
                'nitrogen_requirement': 60,
                'phosphorus_requirement': 20,
                'potassium_requirement': 40,
            },
            {
                'name': 'Wheat',
                'description': 'Cool season crop with high protein content',
                'ideal_temperature_min': 15,
                'ideal_temperature_max': 25,
                'ideal_humidity_min': 40,
                'ideal_humidity_max': 70,
                'ideal_ph_min': 6.0,
                'ideal_ph_max': 7.5,
                'growing_period_days': 140,
                'water_requirements_mm': 400,
                'nitrogen_requirement': 80,
                'phosphorus_requirement': 25,
                'potassium_requirement': 35,
            },
            {
                'name': 'Maize',
                'description': 'Versatile crop used for food and feed',
                'ideal_temperature_min': 20,
                'ideal_temperature_max': 30,
                'ideal_humidity_min': 50,
                'ideal_humidity_max': 80,
                'ideal_ph_min': 5.8,
                'ideal_ph_max': 7.5,
                'growing_period_days': 90,
                'water_requirements_mm': 500,
                'nitrogen_requirement': 100,
                'phosphorus_requirement': 30,
                'potassium_requirement': 40,
            },
            {
                'name': 'Cotton',
                'description': 'Cash crop for fiber production',
                'ideal_temperature_min': 18,
                'ideal_temperature_max': 35,
                'ideal_humidity_min': 40,
                'ideal_humidity_max': 70,
                'ideal_ph_min': 6.0,
                'ideal_ph_max': 7.5,
                'growing_period_days': 180,
                'water_requirements_mm': 700,
                'nitrogen_requirement': 120,
                'phosphorus_requirement': 50,
                'potassium_requirement': 60,
            },
            {
                'name': 'Tomato',
                'description': 'High-value vegetable crop',
                'ideal_temperature_min': 21,
                'ideal_temperature_max': 29,
                'ideal_humidity_min': 60,
                'ideal_humidity_max': 80,
                'ideal_ph_min': 6.0,
                'ideal_ph_max': 6.8,
                'growing_period_days': 75,
                'water_requirements_mm': 400,
                'nitrogen_requirement': 140,
                'phosphorus_requirement': 60,
                'potassium_requirement': 120,
            },
        ]

        crops = []
        for crop_data in crops_data:
            crop = Crop.objects.create(**crop_data)
            crops.append(crop)
            self.stdout.write(f'  Created crop: {crop.name}')

        # Create soil parameters for farmers
        self.stdout.write('Creating soil parameters...')
        for i, farmer in enumerate(farmers):
            soil = SoilParameters.objects.create(
                farmer=farmer,
                soil_type=['clay', 'loam', 'sandy'][i],
                ph_level=6.5 + (i * 0.3),
                nitrogen_content=250 + (i * 50),
                phosphorus_content=40 + (i * 10),
                potassium_content=150 + (i * 30),
                organic_matter=2.5 + (i * 0.5),
                moisture_level=45 + (i * 5)
            )
            self.stdout.write(f'  Created soil data for {farmer.farm_name}')

        # Create environmental data for farmers
        self.stdout.write('Creating environmental data...')
        seasons = ['spring', 'summer', 'autumn', 'winter']
        for i, farmer in enumerate(farmers):
            env = EnvironmentalData.objects.create(
                farmer=farmer,
                temperature_celsius=25 + (i * 2),
                humidity_percentage=70 - (i * 5),
                rainfall_mm=600 + (i * 100),
                altitude_meters=500 + (i * 200),
                sunlight_hours=8 + (i * 0.5),
                wind_speed_kmh=10 + (i * 2),
                season=seasons[i],
                recorded_date=date.today()
            )
            self.stdout.write(f'  Created environmental data for {farmer.farm_name}')

        # Create pest control information
        self.stdout.write('Creating pest control data...')
        pests_data = [
            {
                'crop': crops[0],  # Rice
                'pest_name': 'Armyworm',
                'pest_type': 'insect',
                'symptoms': 'Holes in leaves, skeletonized appearance',
                'organic_control': 'Bacillus thuringiensis (Bt), Neem oil spray, hand picking',
                'chemical_control': 'Pyrethroid insecticides, Spinosad',
                'preventive_measures': 'Crop rotation, remove alternate hosts, early planting',
                'severity_level': 'high',
            },
            {
                'crop': crops[0],  # Rice
                'pest_name': 'Brown Leaf Spot',
                'pest_type': 'disease',
                'symptoms': 'Brown spots with concentric rings on leaves',
                'organic_control': 'Copper fungicide, Potassium bicarbonate spray',
                'chemical_control': 'Carbendazim, Mancozeb',
                'preventive_measures': 'Use disease-resistant varieties, proper spacing, sanitation',
                'severity_level': 'medium',
            },
            {
                'crop': crops[1],  # Wheat
                'pest_name': 'Powdery Mildew',
                'pest_type': 'disease',
                'symptoms': 'White powder-like coating on leaves and stems',
                'organic_control': 'Sulfur powder, Potassium bicarbonate',
                'chemical_control': 'Hexaconazole, Wettable sulfur',
                'preventive_measures': 'Adequate spacing, avoid excessive nitrogen, improve air circulation',
                'severity_level': 'medium',
            },
            {
                'crop': crops[2],  # Maize
                'pest_name': 'Fall Armyworm',
                'pest_type': 'insect',
                'symptoms': 'Ragged holes in leaves, damage to ear and cob',
                'organic_control': 'Hand-picking, Bt spray, pheromone traps',
                'chemical_control': 'Chlorantraniliprole, Flubendiamide',
                'preventive_measures': 'Early planting, crop sanitation, resistant varieties',
                'severity_level': 'high',
            },
            {
                'crop': crops[3],  # Cotton
                'pest_name': 'Spider Mites',
                'pest_type': 'insect',
                'symptoms': 'Fine webbing on leaves, yellowing, leaf drop',
                'organic_control': 'Predatory mites, Neem oil, sulfur spray',
                'chemical_control': 'Dicofol, Fenpyroximate',
                'preventive_measures': 'Maintain humidity, avoid excessive irrigation, spray water',
                'severity_level': 'medium',
            },
        ]

        for pest_data in pests_data:
            pest = PestControl.objects.create(**pest_data)
            self.stdout.write(f'  Created pest control for {pest_data["pest_name"]}')

        # Create crop recommendations
        self.stdout.write('Creating crop recommendations...')
        for farmer in farmers:
            soil_data = farmer.soil_parameters.first()
            env_data = farmer.environmental_data.first()
            if soil_data and env_data:
                for j, crop in enumerate(crops[:3]):
                    score = 85 - (j * 10)
                    recommendation = CropRecommendation.objects.create(
                        farmer=farmer,
                        crop=crop,
                        soil_data=soil_data,
                        environmental_data=env_data,
                        recommendation_score=score,
                        reasoning=f'This crop is well-suited for your farm based on soil pH ({soil_data.ph_level}), temperature ({env_data.temperature_celsius}°C), and humidity ({env_data.humidity_percentage}%).'
                    )
                    self.stdout.write(f'  Created recommendation: {crop.name} for {farmer.farm_name}')

        # Create irrigation schedules
        self.stdout.write('Creating irrigation schedules...')
        for farmer in farmers:
            for crop in crops[:2]:
                schedule = IrrigationSchedule.objects.create(
                    crop=crop,
                    farmer=farmer,
                    soil_moisture_threshold=40,
                    irrigation_amount_mm=50,
                    irrigation_frequency_days=7,
                    optimal_time='morning',
                    schedule_date=date.today(),
                    notes='Water early in morning to reduce evaporation and disease.'
                )
                self.stdout.write(f'  Created irrigation schedule for {crop.name} - {farmer.farm_name}')

        self.stdout.write(self.style.SUCCESS('\n✓ Successfully populated all dummy data!'))
        self.stdout.write(self.style.SUCCESS(f'\nSummary:'))
        self.stdout.write(f'  - {Farmer.objects.count()} Farmers created')
        self.stdout.write(f'  - {Crop.objects.count()} Crops created')
        self.stdout.write(f'  - {SoilParameters.objects.count()} Soil Parameter records created')
        self.stdout.write(f'  - {EnvironmentalData.objects.count()} Environmental Data records created')
        self.stdout.write(f'  - {PestControl.objects.count()} Pest Control records created')
        self.stdout.write(f'  - {CropRecommendation.objects.count()} Crop Recommendations created')
        self.stdout.write(f'  - {IrrigationSchedule.objects.count()} Irrigation Schedules created')
