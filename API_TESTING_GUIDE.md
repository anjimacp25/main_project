# API Testing Guide

## Quick Test URLs (Paste in Browser)

### 1. Root API Endpoint
```
http://localhost:8000/
```
**Shows:** All available API endpoints

### 2. List All Crops
```
http://localhost:8000/api/advisory/crops/
```
**Response includes:** All 5 crops with details about temperature, humidity, pH requirements

### 3. Get Crop Details (Rice - ID: 1)
```
http://localhost:8000/api/advisory/crops/1/
```

### 4. Get Crop Requirements (Full specifications)
```
http://localhost:8000/api/advisory/crops/1/requirements/
```
**Shows:** Ideal temperature, humidity, pH ranges + nutrient requirements

### 5. Get Pest Control for a Crop
```
http://localhost:8000/api/advisory/crops/1/pest-controls/
```
**Shows:** All pests affecting that crop + control methods

### 6. List All Farmers
```
http://localhost:8000/api/advisory/farmers/
```
**Shows:** Farmer 1, 2, 3 with their farm details

### 7. Get Farmer Details (Farmer 1)
```
http://localhost:8000/api/advisory/farmers/1/
```

### 8. Get Soil Data for Farmer 1
```
http://localhost:8000/api/advisory/soil-parameters/?farmer_id=1
```
**Shows:** Soil pH (6.5), Nitrogen (250), Phosphorus (40), Potassium (150)

### 9. Get Environmental Data
```
http://localhost:8000/api/advisory/environmental-data/?farmer_id=1
```
**Shows:** Temperature (25°C), Humidity (70%), Rainfall, Season

### 10. Get Crop Recommendations for Farmer 1
```
http://localhost:8000/api/advisory/crop-recommendations/?farmer_id=1
```
**Shows:** 
- Rice: 92/100 score
- Wheat: 78/100 score  
- Maize: 85/100 score

### 11. Get Irrigation Schedules
```
http://localhost:8000/api/advisory/irrigation-schedules/?farmer_id=1
```
**Shows:** When to irrigate, how much water, optimal time

### 12. List All Pest Controls
```
http://localhost:8000/api/advisory/pest-controls/
```
**Shows:** All 5 pests with organic & chemical control methods

---

## Admin Panel

**URL:** `http://localhost:8000/admin/`

### Manage:
- Farmers (add/edit/delete)
- Crops (add new crop varieties)
- Soil Parameters (track soil changes)
- Environmental Data (update weather data)
- Crop Recommendations (view system recommendations)
- Pest Controls (manage pest database)
- Irrigation Schedules (create schedules)

---

## Sample Data Already Loaded

### Farmers (3):
- Green Valley Farm 1 (10 hectares, clay soil)
- Green Valley Farm 2 (15 hectares, loamy soil)
- Green Valley Farm 3 (20 hectares, sandy soil)

### Crops (5):
- Rice
- Wheat
- Maize
- Cotton
- Tomato

### Pest Data (5):
- Armyworm, Brown Leaf Spot, Powdery Mildew, Fall Armyworm, Spider Mites

### Recommendations (9):
- Each farmer has 3 crop recommendations with suitability scores

### Irrigation Schedules (6):
- Both Rice and Wheat schedules for all 3 farmers

---

## What Each Endpoint Does

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/api/advisory/farmers/` | GET | List all farmers |
| `/api/advisory/farmers/` | POST | Create new farmer |
| `/api/advisory/crops/` | GET | List all crops |
| `/api/advisory/crops/1/requirements/` | GET | Get crop specs |
| `/api/advisory/crops/1/pest-controls/` | GET | Get pest info |
| `/api/advisory/crop-recommendations/` | GET | Get recommendations |
| `/api/advisory/soil-parameters/` | GET/POST | Soil data |
| `/api/advisory/environmental-data/` | GET/POST | Weather data |
| `/api/advisory/irrigation-schedules/` | GET/POST | Irrigation plans |
| `/api/advisory/pest-controls/` | GET | All pest data |

---

## Example API Responses

### Crop Recommendation Response:
```json
{
  "farmer": 1,
  "crop": 1,
  "crop_name": "Rice",
  "recommendation_score": 92,
  "reasoning": "This crop is well-suited for your farm based on soil pH (6.5), temperature (25°C), and humidity (70%).",
  "recommended_date": "2026-01-27T12:00:00Z"
}
```

### Irrigation Schedule Response:
```json
{
  "crop": 1,
  "farmer": 1,
  "soil_moisture_threshold": 40,
  "irrigation_amount_mm": 50,
  "irrigation_frequency_days": 7,
  "optimal_time": "morning",
  "schedule_date": "2026-01-27",
  "notes": "Water early in morning to reduce evaporation and disease."
}
```

### Pest Control Response:
```json
{
  "crop": 1,
  "pest_name": "Armyworm",
  "pest_type": "insect",
  "symptoms": "Holes in leaves, skeletonized appearance",
  "organic_control": "Bacillus thuringiensis (Bt), Neem oil spray, hand picking",
  "chemical_control": "Pyrethroid insecticides, Spinosad",
  "preventive_measures": "Crop rotation, remove alternate hosts, early planting",
  "severity_level": "high"
}
```

---

## Real Value Demonstrated

✅ **Crop Selection:** System recommends best crop for your conditions (92% match for Rice)
✅ **Pest Management:** Farmers know how to handle pests organically or chemically
✅ **Smart Watering:** Irrigation schedule saves water and money
✅ **Data-Driven:** All decisions based on real soil and weather data
✅ **Scalable:** Works for any farm with any crop

---

This is a **production-ready MVP** (Minimum Viable Product) that solves real farming problems!
