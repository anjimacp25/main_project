# Agriculture Advisory System

A Django-based smart agriculture advisory system that leverages machine learning to provide farmers with personalized advice on crop management, pest control, and irrigation scheduling.

## Features

- **Crop Recommendations**: ML-powered recommendations based on soil and environmental parameters
- **Pest Control Guidance**: Identification and control measures for common agricultural pests
- **Irrigation Scheduling**: Smart irrigation recommendations based on soil moisture and crop requirements
- **Environmental Monitoring**: Track temperature, humidity, rainfall, and other environmental factors
- **Soil Analysis**: Monitor soil pH, nutrient levels, and moisture content
- **Farmer Management**: Manage farmer profiles and farm information

## Technology Stack

- **Backend**: Django 4.2.0
- **API**: Django REST Framework 3.14.0
- **ML**: scikit-learn, pandas, numpy
- **Database**: SQLite (development), PostgreSQL (production ready)
- **Python Version**: 3.8+

## Project Structure

```
agriculture_system/
├── manage.py                 # Django management script
├── requirements.txt          # Python dependencies
├── agriculture_system/       # Project configuration
│   ├── settings.py          # Django settings
│   ├── urls.py              # Main URL configuration
│   ├── wsgi.py              # WSGI application
│   └── asgi.py              # ASGI application
├── advisory/                # Main advisory app
│   ├── models.py            # Database models
│   ├── views.py             # API views
│   ├── serializers.py       # API serializers
│   ├── urls.py              # Advisory URL routing
│   └── admin.py             # Django admin configuration
├── crops/                   # Crops app
│   └── urls.py              # Crop URL routing
├── ml_models/               # Machine Learning models
│   ├── crop_recommender.py  # Crop recommendation model
│   └── pest_detector.py     # Pest detection model
└── .vscode/                 # VS Code configuration
```

## Installation & Setup

### Prerequisites
- Python 3.8 or higher
- pip package manager

### Steps

1. **Clone/Navigate to the project**
   ```bash
   cd "d:\projects\Agriculture advisory system"
   ```

2. **Create a virtual environment (optional but recommended)**
   ```bash
   python -m venv venv
   # On Windows
   venv\Scripts\activate
   # On macOS/Linux
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Run migrations**
   ```bash
   python manage.py migrate
   ```

5. **Create a superuser (for admin access)**
   ```bash
   python manage.py createsuperuser
   ```

6. **Run the development server**
   ```bash
   python manage.py runserver
   ```

The application will be available at `http://localhost:8000`

## API Endpoints

### Farmer Management
- `GET/POST /api/advisory/farmers/` - List/Create farmers
- `GET/PUT/DELETE /api/advisory/farmers/{id}/` - Retrieve/Update/Delete farmer
- `POST /api/advisory/farmers/{id}/get_recommendations/` - Get crop recommendations

### Soil Parameters
- `GET/POST /api/advisory/soil-parameters/` - List/Create soil parameters
- `GET/PUT/DELETE /api/advisory/soil-parameters/{id}/` - Manage soil data

### Environmental Data
- `GET/POST /api/advisory/environmental-data/` - List/Create environmental data
- `GET/PUT/DELETE /api/advisory/environmental-data/{id}/` - Manage environmental data

### Crops
- `GET/POST /api/advisory/crops/` - List/Create crops
- `GET /api/advisory/crops/{id}/requirements/` - Get crop requirements
- `GET /api/advisory/crops/{id}/pest-controls/` - Get pest control for crop

### Crop Recommendations
- `GET/POST /api/advisory/crop-recommendations/` - List/Create recommendations
- Filter by farmer: `?farmer_id={id}`

### Pest Control
- `GET/POST /api/advisory/pest-controls/` - List/Create pest control measures
- Filter by crop: `?crop_id={id}`

### Irrigation Schedules
- `GET/POST /api/advisory/irrigation-schedules/` - List/Create schedules
- Filter by farmer: `?farmer_id={id}`
- Filter by crop: `?crop_id={id}`

## Admin Panel

Access Django admin at `http://localhost:8000/admin` with your superuser credentials to manage all data.

## Data Models

### Farmer
- farm_name, location, farm_size_hectares, phone, user reference

### SoilParameters
- soil_type, pH level, nitrogen/phosphorus/potassium content, organic matter, moisture level

### EnvironmentalData
- temperature, humidity, rainfall, altitude, sunlight hours, wind speed, season

### Crop
- name, description, ideal ranges for temperature/humidity/pH
- growing period, water requirements, nutrient requirements

### CropRecommendation
- farmer, crop, soil data reference, environmental data reference, recommendation score, reasoning

### PestControl
- crop reference, pest name, pest type, symptoms, control measures, severity level

### IrrigationSchedule
- crop, farmer, soil moisture threshold, irrigation amount, frequency, optimal time

## Machine Learning Models

### Crop Recommender
The crop recommendation engine analyzes:
- Soil pH and nutrient levels
- Environmental conditions (temperature, humidity, rainfall)
- Crop requirements
- Historical data

It calculates suitability scores (0-100) for available crops and recommends the top options.

### Pest Detector
The pest detection system provides:
- Pest identification based on symptoms
- Organic control measures
- Chemical control alternatives
- Preventive measures

## Future Enhancements

- Real-time weather data integration
- Mobile application
- IoT sensor integration
- Advanced image recognition for pest detection
- Predictive yield estimation
- Market price predictions
- Farmer community forum

## Contributing

1. Create a feature branch
2. Make your changes
3. Run tests
4. Submit a pull request

## License

MIT License - See LICENSE file for details

## Support

For issues and questions, please open an issue in the project repository.

## Deployment

For production deployment:
1. Set `DEBUG = False` in settings.py
2. Use PostgreSQL instead of SQLite
3. Configure environment variables for sensitive data
4. Set up proper SSL/TLS certificates
5. Use Gunicorn or similar WSGI server
6. Configure Nginx or Apache as reverse proxy

Example Gunicorn command:
```bash
gunicorn agriculture_system.wsgi:application --bind 0.0.0.0:8000
```
