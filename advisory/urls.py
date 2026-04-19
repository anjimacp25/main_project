from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    FarmerViewSet, SoilParametersViewSet, EnvironmentalDataViewSet,
    CropViewSet, CropRecommendationViewSet, PestControlViewSet,
    IrrigationScheduleViewSet, DiseaseReportViewSet, DashboardStatsViewSet,
    farmer_dashboard, farmer_recommendations, farmer_logout, fertilizer_calculator,
    season_analysis, yield_guide, my_crops, add_crop, crop_tracker, disease_analysis,
    disease_image_analysis, get_weather_data
)

router = DefaultRouter()
router.register(r'farmers', FarmerViewSet, basename='farmer')
router.register(r'soil-parameters', SoilParametersViewSet, basename='soil-parameters')
router.register(r'environmental-data', EnvironmentalDataViewSet, basename='environmental-data')
router.register(r'crops', CropViewSet, basename='crop')
router.register(r'crop-recommendations', CropRecommendationViewSet, basename='crop-recommendation')
router.register(r'pest-controls', PestControlViewSet, basename='pest-control')
router.register(r'irrigation-schedules', IrrigationScheduleViewSet, basename='irrigation-schedule')
router.register(r'disease-reports', DiseaseReportViewSet, basename='disease-report')
router.register(r'dashboard-stats', DashboardStatsViewSet, basename='dashboard-stats')

urlpatterns = [
    path('', include(router.urls)),
    path('fertilizer-calculator/', fertilizer_calculator, name='fertilizer_calculator'),
    path('season-analysis/', season_analysis, name='season_analysis'),
    path('yield-guide/', yield_guide, name='yield_guide'),
    path('my-crops/', my_crops, name='my_crops'),
    path('add-crop/', add_crop, name='add_crop'),
    path('crop-tracker/<int:crop_id>/', crop_tracker, name='crop_tracker'),
    path('disease-analysis/', disease_analysis, name='disease_analysis'),
    path('disease-image-analysis/', disease_image_analysis, name='disease_image_analysis'),
    path('get-weather/', get_weather_data, name='get_weather_data'),
]
