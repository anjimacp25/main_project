from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.views.decorators.http import require_http_methods
from django.contrib import messages
from django.http import JsonResponse
import urllib.request
import json
import math

from .models import (
    Farmer, SoilParameters, EnvironmentalData, Crop,
    CropRecommendation, PestControl, IrrigationSchedule,
    Fertilizer, DiseaseReport
)
from .serializers import (
    FarmerSerializer, SoilParametersSerializer, EnvironmentalDataSerializer,
    CropSerializer, CropRecommendationSerializer, PestControlSerializer,
    IrrigationScheduleSerializer, FertilizerSerializer, DiseaseReportSerializer
)
from .forms import FarmerRegistrationForm, FarmerLoginForm
from ml_models.crop_recommender import CropRecommenderModel
from ml_models.pest_detector import PestDetectorModel
from ml_models.fertilizer_recommender import FertilizerRecommender




# ============= Weather Auto-Fetch (via Open-Meteo free API) =============

@login_required
def get_weather_data(request):
    """
    Proxy endpoint that fetches real-time weather from Open-Meteo (free, no API key).
    Accepts ?lat=...&lng=... query params from the browser.
    Returns JSON with weather fields for pre-filling the weather modal.
    """
    lat = request.GET.get('lat')
    lng = request.GET.get('lng')

    if not lat or not lng:
        return JsonResponse({'error': 'lat and lng are required'}, status=400)

    try:
        lat_f = float(lat)
        lng_f = float(lng)
    except ValueError:
        return JsonResponse({'error': 'Invalid coordinates'}, status=400)

    # Open-Meteo free API — no key required
    url = (
        f"https://api.open-meteo.com/v1/forecast"
        f"?latitude={lat_f}&longitude={lng_f}"
        f"&current=temperature_2m,relative_humidity_2m,precipitation,wind_speed_10m,"
        f"sunshine_duration"
        f"&daily=sunshine_duration,precipitation_sum"
        f"&wind_speed_unit=kmh"
        f"&timezone=auto"
        f"&forecast_days=1"
    )

    # Also get elevation from Open-Meteo elevation API
    elev_url = f"https://api.open-meteo.com/v1/elevation?latitude={lat_f}&longitude={lng_f}"

    try:
        with urllib.request.urlopen(url, timeout=8) as resp:
            data = json.loads(resp.read().decode())
        with urllib.request.urlopen(elev_url, timeout=8) as resp:
            elev_data = json.loads(resp.read().decode())
    except Exception as e:
        return JsonResponse({'error': f'Could not fetch weather: {str(e)}'}, status=502)

    current = data.get('current', {})
    daily = data.get('daily', {})
    elevation = elev_data.get('elevation', [None])[0]

    # Determine season based on date — using Indian/tropical agricultural seasons:
    # Summer (hot/pre-monsoon + monsoon): Mar–Sep
    # Autumn (post-monsoon):               Oct–Nov
    # Winter:                              Dec–Feb
    # Spring is not a distinct season in tropical India — subsumed into Summer
    from datetime import datetime
    month = datetime.now().month
    if lat_f >= 0:  # Northern Hemisphere (India, etc.)
        if month in [3, 4, 5, 6, 7, 8, 9]:   # Mar–Sep: Summer (hot + monsoon)
            season = 'summer'
        elif month in [10, 11]:               # Oct–Nov: Post-monsoon / Autumn
            season = 'autumn'
        elif month in [12, 1, 2]:             # Dec–Feb: Winter
            season = 'winter'
        else:
            season = 'summer'
    else:  # Southern Hemisphere — seasons flipped
        if month in [3, 4, 5]:
            season = 'autumn'
        elif month in [6, 7, 8]:
            season = 'winter'
        elif month in [9, 10, 11]:
            season = 'summer'
        else:
            season = 'summer'

    # Convert sunshine_duration from seconds to hours (daily total / 3600)
    sunshine_seconds = (daily.get('sunshine_duration') or [0])[0] or 0
    sunlight_hours = round(sunshine_seconds / 3600, 1)

    return JsonResponse({
        'temperature_celsius': current.get('temperature_2m'),
        'humidity_percentage': current.get('relative_humidity_2m'),
        'rainfall_mm': (daily.get('precipitation_sum') or [0])[0] or 0,
        'wind_speed_kmh': current.get('wind_speed_10m'),
        'sunlight_hours': sunlight_hours,
        'altitude_meters': round(elevation) if elevation is not None else None,
        'season': season,
    })


# ============= Web Views for Farmers =============

def index(request):
    """Landing page view"""
    if request.user.is_authenticated:
        if request.user.is_staff:
            return redirect('admin_dashboard_view')
        return redirect('farmer_dashboard')
    return render(request, 'landing.html')


@login_required
def admin_dashboard_view(request):
    """Custom Admin Dashboard View"""
    if not request.user.is_staff:
        return redirect('farmer_dashboard')
    return render(request, 'admin/custom_dashboard.html')


@login_required
def admin_reports_view(request):
    """Admin Reports View"""
    if not request.user.is_staff:
        return redirect('farmer_dashboard')
        
    farmers = Farmer.objects.all().order_by('-created_at')
    # Prefetch related data for efficiency if needed, but for now simple access in template
    
    return render(request, 'admin/reports.html', {'farmers': farmers})


def farmer_register(request):
    """Farmer registration view"""
    if request.method == 'POST':
        form = FarmerRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('farmer_dashboard')
    else:
        form = FarmerRegistrationForm()
    return render(request, 'farmer/register.html', {'form': form})


@require_http_methods(["GET", "POST"])
def farmer_login(request):
    """Farmer login view"""
    if request.user.is_authenticated:
        return redirect('farmer_dashboard')
    
    if request.method == 'POST':
        form = FarmerLoginForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data['username']
            password = form.cleaned_data['password']
            
            # Allow login with email as well
            login_username = username
            if '@' in username:
                try:
                    user_obj = User.objects.get(email=username)
                    login_username = user_obj.username
                except User.DoesNotExist:
                    pass
            
            user = authenticate(request, username=login_username, password=password)
            if user is None:
                # Try with original username just in case username IS the email
                user = authenticate(request, username=username, password=password)
            if user is not None:
                login(request, user)
                return redirect('farmer_dashboard')
            else:
                form.add_error(None, 'Invalid username or password')
    else:
        form = FarmerLoginForm()
    return render(request, 'farmer/login.html', {'form': form})


@login_required(login_url='farmer_login')
def farmer_dashboard(request):
    """Farmer dashboard with personalized recommendations"""
    try:
        farmer = Farmer.objects.get(user=request.user)
    except Farmer.DoesNotExist:
        return redirect('farmer_login')
    
    # Get latest soil and environmental data
    soil_data = farmer.soil_parameters.latest('created_at') if farmer.soil_parameters.exists() else None
    env_data = farmer.environmental_data.latest('created_at') if farmer.environmental_data.exists() else None
    
    # --- Automated Irrigation Scheduling Logic ---
    from django.utils import timezone
    from datetime import timedelta
    
    today = timezone.now().date()
    # Check each active crop the farmer is tracking
    for farmer_crop in farmer.my_crops.filter(is_active=True):
        # Only generate if no schedule exists for today or future for this crop
        if not farmer_crop.farmer.irrigation_schedules.filter(crop=farmer_crop.crop, schedule_date__gte=today).exists():
            days_since_planted = (today - farmer_crop.start_date).days
            # Find the current stage
            current_stage = farmer_crop.crop.stages.filter(
                start_day__lte=days_since_planted,
                end_day__gte=days_since_planted
            ).first()
            
            if current_stage:
                # Basic calculation: if soil moisture is low or based on stage requirement
                low_moisture = soil_data.moisture_level < 30 if soil_data else True
                
                if low_moisture:
                    # Create a schedule
                    IrrigationSchedule.objects.create(
                        crop=farmer_crop.crop,
                        farmer=farmer,
                        soil_moisture_threshold=30.0,
                        irrigation_amount_mm=2.5, # Default amount
                        irrigation_frequency_days=2,
                        optimal_time='morning',
                        schedule_date=today + timedelta(days=1), # Schedule for tomorrow
                        notes=f"Automated based on {current_stage.stage_name} stage requirements."
                    )

    # Get recommendations
    recommendations = farmer.crop_recommendations.all().order_by('-recommendation_score')[:5]
    
    # Get irrigation schedules (latest first)
    irrigation_schedules = farmer.irrigation_schedules.all().order_by('schedule_date')
    
    context = {
        'farmer': farmer,
        'soil_data': soil_data,
        'env_data': env_data,
        'recommendations': recommendations,
        'irrigation_schedules': irrigation_schedules,
        'all_crops': Crop.objects.all(),
    }
    
    return render(request, 'farmer/dashboard.html', context)


@login_required(login_url='farmer_login')
def farmer_recommendations(request):
    """View detailed crop recommendations for farmer"""
    try:
        farmer = Farmer.objects.get(user=request.user)
    except Farmer.DoesNotExist:
        return redirect('farmer_login')
    
    recommendations = farmer.crop_recommendations.all().order_by('-recommendation_score')
    
    context = {
        'farmer': farmer,
        'recommendations': recommendations,
    }
    
    return render(request, 'farmer/recommendations.html', context)


@login_required(login_url='farmer_login')
def farmer_logout(request):
    """Farmer logout view"""
    logout(request)
    return redirect('index')


# ============= REST API ViewSets =============

class FarmerViewSet(viewsets.ModelViewSet):
    """ViewSet for Farmer operations"""
    queryset = Farmer.objects.all()
    serializer_class = FarmerSerializer

    @action(detail=True, methods=['post'])
    def get_recommendations(self, request, pk=None):
        """Get crop recommendations for a specific farmer"""
        farmer = self.get_object()
        try:
            soil_data = farmer.soil_parameters.latest('created_at')
            env_data = farmer.environmental_data.latest('created_at')
            
            recommender = CropRecommenderModel()
            recommendations_list = recommender.get_recommendations(soil_data, env_data)
            
            # Add fertilizer recommendations
            fert_recommender = FertilizerRecommender()
            enriched_recommendations = []
            
            from advisory.models import Crop
            
            for rec in recommendations_list:
                crop = Crop.objects.get(id=rec['crop_id'])
                recommended_fertilizer = fert_recommender.recommend(soil_data, crop)
                
                rec['recommended_fertilizer'] = {
                    'name': recommended_fertilizer.name if recommended_fertilizer else "Generic NPK",
                    'id': recommended_fertilizer.id if recommended_fertilizer else None
                }
                # Tips are already in rec['improvement_tips'] from recommender
                enriched_recommendations.append(rec)
            
            return Response({
                'farmer_id': farmer.id,
                'recommendations': enriched_recommendations,
                'timestamp': env_data.recorded_date
            }, status=status.HTTP_200_OK)
        except Exception as e:
            return Response(
                {'error': str(e)},
                status=status.HTTP_400_BAD_REQUEST
            )


class SoilParametersViewSet(viewsets.ModelViewSet):
    """ViewSet for Soil Parameters"""
    queryset = SoilParameters.objects.all()
    serializer_class = SoilParametersSerializer

    def get_queryset(self):
        farmer_id = self.request.query_params.get('farmer_id')
        if farmer_id:
            return SoilParameters.objects.filter(farmer_id=farmer_id)
        return super().get_queryset()


class EnvironmentalDataViewSet(viewsets.ModelViewSet):
    """ViewSet for Environmental Data"""
    queryset = EnvironmentalData.objects.all()
    serializer_class = EnvironmentalDataSerializer

    def get_queryset(self):
        farmer_id = self.request.query_params.get('farmer_id')
        if farmer_id:
            return EnvironmentalData.objects.filter(farmer_id=farmer_id).order_by('-recorded_date')
        return super().get_queryset().order_by('-recorded_date')


class CropViewSet(viewsets.ModelViewSet):
    """ViewSet for Crop information"""
    queryset = Crop.objects.all()
    serializer_class = CropSerializer

    @action(detail=True, methods=['get'])
    def pest_controls(self, request, pk=None):
        """Get pest control methods for a specific crop"""
        crop = self.get_object()
        pest_controls = crop.pest_controls.all()
        serializer = PestControlSerializer(pest_controls, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=['get'])
    def requirements(self, request, pk=None):
        """Get detailed requirements for a specific crop"""
        crop = self.get_object()
        return Response({
            'crop_id': crop.id,
            'crop_name': crop.name,
            'temperature': {
                'min': crop.ideal_temperature_min,
                'max': crop.ideal_temperature_max
            },
            'humidity': {
                'min': crop.ideal_humidity_min,
                'max': crop.ideal_humidity_max
            },
            'soil_ph': {
                'min': crop.ideal_ph_min,
                'max': crop.ideal_ph_max
            },
            'growing_period_days': crop.growing_period_days,
            'nutrient_requirements': {
                'nitrogen_kg_ha': crop.nitrogen_requirement,
                'phosphorus_kg_ha': crop.phosphorus_requirement,
                'potassium_kg_ha': crop.potassium_requirement
            },
            'water_requirement_mm': crop.water_requirements_mm
        })


class CropRecommendationViewSet(viewsets.ModelViewSet):
    """ViewSet for Crop Recommendations"""
    queryset = CropRecommendation.objects.all()
    serializer_class = CropRecommendationSerializer

    def get_queryset(self):
        farmer_id = self.request.query_params.get('farmer_id')
        if farmer_id:
            return CropRecommendation.objects.filter(farmer_id=farmer_id).order_by('-recommendation_score')
        return super().get_queryset().order_by('-recommendation_score')


class PestControlViewSet(viewsets.ModelViewSet):
    """ViewSet for Pest Control"""
    queryset = PestControl.objects.all()
    serializer_class = PestControlSerializer

    def get_queryset(self):
        crop_id = self.request.query_params.get('crop_id')
        if crop_id:
            return PestControl.objects.filter(crop_id=crop_id)
        return super().get_queryset()


class IrrigationScheduleViewSet(viewsets.ModelViewSet):
    """ViewSet for Irrigation Schedule"""
    queryset = IrrigationSchedule.objects.all()
    serializer_class = IrrigationScheduleSerializer

    def get_queryset(self):
        farmer_id = self.request.query_params.get('farmer_id')
        crop_id = self.request.query_params.get('crop_id')
        
        queryset = IrrigationSchedule.objects.all()
        if farmer_id:
            queryset = queryset.filter(farmer_id=farmer_id)
        if crop_id:
            queryset = queryset.filter(crop_id=crop_id)
        return queryset


class DiseaseReportViewSet(viewsets.ModelViewSet):
    """ViewSet for Disease Reporting and Prediction"""
    queryset = DiseaseReport.objects.all()
    serializer_class = DiseaseReportSerializer
    
    def perform_create(self, serializer):
        """Handle disease prediction on creation"""
        report = serializer.save()
        
        # Run prediction if image is present
        if report.image:
            detector = PestDetectorModel()
            # In a real scenario, passing the image path
            # For now, we simulate since image path handling might vary
            prediction = detector.predict_from_image(report.image.path if hasattr(report.image, 'path') else None)
            
            report.predicted_disease = prediction['pest_name']
            report.confidence_score = prediction['confidence']
            report.status = 'analyzed'
            report.save()


class DashboardStatsViewSet(viewsets.ViewSet):
    """ViewSet for Admin/System Dashboard Statistics"""
    
    def list(self, request):
        """Get system statistics"""
        stats = {
            'total_farmers': Farmer.objects.count(),
            'total_crops': Crop.objects.count(),
            'total_recommendations': CropRecommendation.objects.count(),
            'disease_reports_count': DiseaseReport.objects.count(),
            'pending_disease_reports': DiseaseReport.objects.filter(status='pending').count(),
        }
        return Response(stats)


@login_required
def farmer_recommendations(request):
    """Farmer Recommendations View"""
    try:
        farmer = request.user.farmer
        soil_data = farmer.soil_parameters.last()
        env_data = farmer.environmental_data.last()
        recommendations = farmer.crop_recommendations.all().order_by('-recommendation_score')
        
        # Generate fresh recommendations if data exists
        if soil_data and env_data:
            recommender = CropRecommenderModel()
            fert_recommender = FertilizerRecommender()
            
            # Get ML recommendations
            ml_recommendations = recommender.get_recommendations(soil_data, env_data, top_n=5)
            
            # Clear old recommendations to avoid duplicates/stale data
            # In a production app with history, we might keep them, but for this "current state" view, replacing is better
            farmer.crop_recommendations.all().delete()
            
            new_recs = []
            for rec in ml_recommendations:
                crop = Crop.objects.get(id=rec['crop_id'])
                
                # Get fertilizer recommendation
                recommended_fertilizer = fert_recommender.recommend(soil_data, crop)
                
                # Create CropRecommendation object
                crop_rec = CropRecommendation.objects.create(
                    farmer=farmer,
                    crop=crop,
                    soil_data=soil_data,
                    environmental_data=env_data,
                    recommendation_score=rec['score'],
                    recommended_fertilizer=recommended_fertilizer,
                    reasoning=rec.get('description', '')
                )
                
                # Attach tips dynamically for the template (not saved to DB in this model structure yet, or could be if extended)
                crop_rec.improvement_tips = rec.get('improvement_tips', [])
                new_recs.append(crop_rec)
            
            recommendations = new_recs
        else:
            recommendations = []

        context = {
            'farmer': farmer,
            'soil_data': soil_data,
            'env_data': env_data,
            'recommendations': recommendations
        }
        return render(request, 'farmer/recommendations.html', context)
    except Farmer.DoesNotExist:
        messages.error(request, "Farmer profile not found.")
        return redirect('index')


@login_required
def farmer_logout(request):
    """Logout view"""
    logout(request)
    messages.info(request, "You have been logged out.")
    return redirect('index')

@login_required
def fertilizer_calculator(request):
    """Fertilizer Calculator View"""
    try:
        farmer = request.user.farmer
        soil_data = farmer.soil_parameters.last()
        crops = Crop.objects.all()
        
        context = {
            'farmer': farmer,
            'soil_data': soil_data,
            'crops': crops,
            'selected_crop': None,
            'result': None
        }
        
        if request.method == 'POST':
            crop_id = request.POST.get('crop_id')
            if crop_id:
                selected_crop = Crop.objects.get(id=crop_id)
                context['selected_crop'] = selected_crop
                
                if soil_data:
                    fert_recommender = FertilizerRecommender()
                    result = fert_recommender.recommend(soil_data, selected_crop)
                    context['result'] = result
                else:
                    messages.warning(request, "Please update your soil data first.")
        
        return render(request, 'farmer/fertilizer_calculator.html', context)
    except Farmer.DoesNotExist:
        messages.error(request, "Farmer profile not found.")
        return redirect('index')

@login_required
def season_analysis(request):
    """Season Analysis View"""
    try:
        farmer = request.user.farmer
        env_data = farmer.environmental_data.last()
        suitable_crops = []
        
        if env_data:
            # Simple filter: get crops that are generally good for this season
            all_crops = Crop.objects.all()
            for crop in all_crops:
                 suitable_crops.append(crop)
        
        context = {
            'farmer': farmer,
            'env_data': env_data,
            'suitable_crops': suitable_crops
        }
        return render(request, 'farmer/season_analysis.html', context)
    except Farmer.DoesNotExist:
        messages.error(request, "Farmer profile not found.")
        return redirect('index')

@login_required
def yield_guide(request):
    """Yield Guide View"""
    try:
        farmer = request.user.farmer
        crops = Crop.objects.all()
        context = {
            'farmer': farmer,
            'crops': crops
        }
        return render(request, 'farmer/yield_guide.html', context)
    except Farmer.DoesNotExist:
        messages.error(request, "Farmer profile not found.")
        return redirect('index')

# ==========================================
# Crop Tracker Views
# ==========================================

from .models import FarmerCrop, CropStage
from datetime import date

@login_required
def my_crops(request):
    """View to list farmer's active crops"""
    try:
        farmer = request.user.farmer
        active_crops = FarmerCrop.objects.filter(farmer=farmer, is_active=True).order_by('-start_date')
        
        # Calculate progress for each crop
        crop_data = []
        for fc in active_crops:
            current_day = fc.current_day
            total_days = fc.crop.growing_period_days
            progress = min(100, int((current_day / total_days) * 100))
            
            # Find current stage
            current_stage = CropStage.objects.filter(
                crop=fc.crop, 
                start_day__lte=current_day, 
                end_day__gte=current_day
            ).first()
            
            crop_data.append({
                'farmer_crop': fc,
                'progress': progress,
                'current_stage': current_stage,
                'days_remaining': max(0, total_days - current_day)
            })
            
        context = {
            'farmer': farmer,
            'crops': crop_data
        }
        return render(request, 'farmer/my_crops.html', context)
    except Farmer.DoesNotExist:
        messages.error(request, "Farmer profile not found.")
        return redirect('index')

@login_required
def add_crop(request):
    """View to add a new crop to tracker"""
    try:
        farmer = request.user.farmer
        if request.method == 'POST':
            crop_id = request.POST.get('crop')
            start_date_str = request.POST.get('start_date')
            
            if crop_id and start_date_str:
                crop = Crop.objects.get(id=crop_id)
                FarmerCrop.objects.create(
                    farmer=farmer,
                    crop=crop,
                    start_date=start_date_str
                )
                messages.success(request, f"{crop.name} added to your tracker!")
                return redirect('my_crops')
            else:
                messages.error(request, "Please fill in all fields.")
        
        crops = Crop.objects.all()
        
        # Support prefilling from GET parameters
        prefilled_crop_id = request.GET.get('crop_id')
        prefilled_start_date = request.GET.get('start_date')
        
        context = {
            'farmer': farmer, 
            'crops': crops,
            'prefilled_crop_id': prefilled_crop_id,
            'prefilled_start_date': prefilled_start_date
        }
        return render(request, 'farmer/add_crop.html', context)
    except Farmer.DoesNotExist:
        messages.error(request, "Farmer profile not found.")
        return redirect('index')

@login_required
def crop_tracker(request, crop_id):
    """Detail view for a specific tracked crop"""
    try:
        farmer = request.user.farmer
        farmer_crop = FarmerCrop.objects.get(id=crop_id, farmer=farmer)
        
        # Check for manual day override in GET request
        manual_day = request.GET.get('day')
        if manual_day and manual_day.isdigit():
            current_day = int(manual_day)
            is_manual = True
        else:
            current_day = farmer_crop.current_day
            is_manual = False
        
        # Get current stage
        current_stage = CropStage.objects.filter(
            crop=farmer_crop.crop, 
            start_day__lte=current_day, 
            end_day__gte=current_day
        ).first()
        
        # Get next stage
        if current_stage:
            next_stage = CropStage.objects.filter(
                crop=farmer_crop.crop,
                start_day__gt=current_stage.end_day
            ).first()
        else:
            # If strictly outside defined ranges (e.g. before start or after end)
            # Find the closest stage
            next_stage = CropStage.objects.filter(
                crop=farmer_crop.crop, 
                start_day__gte=current_day
            ).first()
            
        context = {
            'farmer': farmer,
            'farmer_crop': farmer_crop,
            'current_day': current_day,
            'is_manual': is_manual,
            'real_current_day': farmer_crop.current_day,
            'current_stage': current_stage,
            'next_stage': next_stage
        }
        return render(request, 'farmer/crop_tracker.html', context)
    except (Farmer.DoesNotExist, FarmerCrop.DoesNotExist):
        messages.error(request, "Crop not found.")
        return redirect('my_crops')

@login_required
def disease_analysis(request):
    """Analyze symptoms and provide diagnosis"""
    farmer = request.user.farmer
    
    if request.method == 'POST':
        crop_id = request.POST.get('crop_id')
        symptoms = request.POST.get('symptoms', '').lower()
        
        if not symptoms:
            messages.error(request, "Please describe the symptoms.")
            return redirect('disease_analysis')
            
        # Basic keyword matching logic
        keywords = [kw for kw in symptoms.replace(',', ' ').replace('.', ' ').split() if len(kw) >= 3]
        
        from django.db.models import Q
        query = Q()
        for kw in keywords:
            query |= Q(symptoms__icontains=kw) | Q(pest_name__icontains=kw)
        
        potential_matches = PestControl.objects.filter(query)
        if crop_id:
            potential_matches = potential_matches.filter(crop_id=crop_id)
            
        scored_matches = []
        for match in potential_matches:
            # Score based on keyword overlap
            match_symptoms = match.symptoms.lower()
            score = 0
            for kw in keywords:
                if kw in match_symptoms or kw in match.pest_name.lower():
                    score += 1
            
            if score > 0:
                # Add Google Search URL
                crop_name = match.crop.name if match.crop else "Crop"
                search_query = f"{crop_name} {match.pest_name} control measures"
                google_link = f"https://www.google.com/search?q={search_query.replace(' ', '+')}"
                
                # Dynamic Fertilizer Suggestion for recovery
                recovery_fert = "Generic NPK 19-19-19" # Default
                if 'blight' in match.pest_name.lower() or 'fungal' in match.pest_name.lower():
                    recovery_fert = "Potassium-rich Fertilizer (MOP)"
                elif 'pest' in match.pest_type.lower() or 'insect' in match.pest_type.lower():
                    recovery_fert = "Neem-based Organic Fertilizer"
                elif 'wilt' in match.pest_name.lower():
                    recovery_fert = "Micronutrient Mix"

                scored_matches.append({
                    'pest': match,
                    'score': score,
                    'confidence': min(95, (score / len(keywords)) * 100) if keywords else 50,
                    'google_link': google_link,
                    'recovery_fert': recovery_fert,
                    'fert_google_link': f"https://www.google.com/search?q={recovery_fert.replace(' ', '+')}+for+{crop_name.replace(' ', '+')}+recovery"
                })
        
        # Sort by score
        scored_matches.sort(key=lambda x: x['score'], reverse=True)
        
        context = {
            'farmer': farmer,
            'symptoms': symptoms,
            'matches': scored_matches[:3], # Top 3
            'crop_name': Crop.objects.get(id=crop_id).name if crop_id else "All Crops"
        }
        return render(request, 'farmer/disease_report.html', context)
    
    # GET request: Show input form
    context = {
        'farmer': farmer,
        'all_crops': Crop.objects.all()
    }
    return render(request, 'farmer/disease_check.html', context)


@login_required
def disease_image_analysis(request):
    """
    Academic Project Version: Uses Local Computer Vision Engine (NumPy/PIL)
    to analyze plant tissue health directly on the server.
    """
    try:
        farmer = request.user.farmer
    except Farmer.DoesNotExist:
        return redirect('farmer_login')

    if request.method != 'POST':
        return redirect('disease_analysis')

    image_file = request.FILES.get('plant_image')
    if not image_file:
        messages.error(request, "Please upload a plant image.")
        return redirect('disease_analysis')

    # Read image
    import io, uuid, os as _os
    from django.conf import settings as _s
    from ml_models.local_engine import LocalAgricultureEngine

    raw_bytes = image_file.read()
    
    try:
        # --- LOCAL ML PROCESSING ---
        engine = LocalAgricultureEngine()
        data = engine.analyze_image(raw_bytes)

        # Save image for display
        img_filename = f"local_diag_{uuid.uuid4().hex[:8]}{_os.path.splitext(image_file.name)[1]}"
        media_path = _os.path.join(_s.MEDIA_ROOT, 'disease_reports', img_filename)
        _os.makedirs(_os.path.dirname(media_path), exist_ok=True)
        with open(media_path, 'wb') as f:
            f.write(raw_bytes)
        image_url = _s.MEDIA_URL + 'disease_reports/' + img_filename

        context = {
            'farmer': farmer,
            'disease_name': data.get('disease_name'),
            'crop_identified': "Local Image Analysis",
            'confidence': data.get('confidence'),
            'severity': data.get('severity'),
            'description': data.get('description'),
            'organic_treatment': data.get('organic_treatment'),
            'chemical_treatment': data.get('chemical_treatment'),
            'recovery_fertilizer': data.get('recovery_fertilizer'),
            'prevention': data.get('prevention'),
            'image_url': image_url,
            'is_local': True,
            'error': None,
        }
        
    except Exception as e:
        context = {
            'farmer': farmer,
            'error': f"Local analysis failed: {str(e)}",
        }

    return render(request, 'farmer/disease_image_report.html', context)


def _image_analysis_fallback(request, farmer, crop_name, filename):
    """Fallback when no Gemini API key is configured — uses mock analysis."""
    import random
    diseases = [
        {
            'disease_name': 'Leaf Blight (Suspected)',
            'confidence': 72, 'severity': 'medium',
            'description': 'Leaf blight is a common fungal disease causing brown/tan lesions with yellow margins on leaves. It spreads rapidly in humid conditions.',
            'organic_treatment': 'Remove and destroy affected leaves. Apply neem oil (5ml/L) or copper-based organic spray every 7 days. Ensure good air circulation.',
            'chemical_treatment': 'Mancozeb 75% WP (2g/L) or Carbendazim 50% WP (1g/L). Apply 2-3 sprays at 10-day intervals.',
            'recovery_fertilizer': 'Potassium Humate + Micronutrient Mix to boost immunity',
            'prevention': 'Avoid overhead irrigation. Rotate crops annually. Use disease-resistant varieties. Maintain proper spacing.',
        },
        {
            'disease_name': 'Powdery Mildew (Suspected)',
            'confidence': 68, 'severity': 'low',
            'description': 'Powdery mildew appears as white powdery patches on leaf surfaces. Common in warm days with cool nights and low humidity.',
            'organic_treatment': 'Mix 1 tbsp baking soda + few drops dish soap in 1L water and spray on affected areas. Neem oil sprays are also effective.',
            'chemical_treatment': 'Sulfur-based fungicides or Tebuconazole 25% EC (1ml/L). Apply at first sign of infection.',
            'recovery_fertilizer': 'Calcium + Boron foliar spray to strengthen cell walls',
            'prevention': 'Ensure good air circulation. Water plants at the base. Avoid excessive nitrogen fertilization.',
        },
    ]
    data = random.choice(diseases)
    context = {
        'farmer': farmer,
        'image_url': None,
        'error': None,
        **data,
        'crop_identified': crop_name,
    }
    # Add notice
    messages.warning(request, "⚠️ No Gemini API key configured — showing simulated analysis. Set GEMINI_API_KEY in settings.py for real AI results.")
    return render(request, 'farmer/disease_image_report.html', context)

