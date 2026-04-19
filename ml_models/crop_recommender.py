"""
Crop Recommender ML Model
Uses machine learning to recommend suitable crops based on soil and environmental parameters
"""

import numpy as np
from sklearn.preprocessing import StandardScaler
import joblib
import os


class CropRecommenderModel:
    """Machine Learning model for crop recommendation"""
    
    def __init__(self):
        self.model_path = os.path.join(os.path.dirname(__file__), 'trained_models', 'crop_recommender.pkl')
        self.scaler_path = os.path.join(os.path.dirname(__file__), 'trained_models', 'scaler.pkl')
        self.crop_mapping = self._get_crop_mapping()
        
    def _get_crop_mapping(self):
        """Map crop indices to crop names"""
        return {
            0: 'Rice',
            1: 'Wheat',
            2: 'Maize',
            3: 'Cotton',
            4: 'Sugar Cane',
            5: 'Potato',
            6: 'Tomato',
            7: 'Onion',
            8: 'Barley',
            9: 'Soybean'
        }
    
    def prepare_features(self, soil_data, env_data):
        """Prepare features from soil and environmental data"""
        # Extract features from soil parameters
        features = [
            soil_data.ph_level,
            soil_data.nitrogen_content,
            soil_data.phosphorus_content,
            soil_data.potassium_content,
            soil_data.organic_matter,
            soil_data.moisture_level,
        ]
        
        # Extract features from environmental data
        features.extend([
            env_data.temperature_celsius,
            env_data.humidity_percentage,
            env_data.rainfall_mm,
            env_data.altitude_meters,
            env_data.sunlight_hours,
            env_data.wind_speed_kmh,
        ])
        
        return np.array(features).reshape(1, -1)
    
    def get_recommendations(self, soil_data, env_data, top_n=3):
        """
        Get top N crop recommendations based on soil and environmental parameters
        
        Args:
            soil_data: SoilParameters instance
            env_data: EnvironmentalData instance
            top_n: Number of top recommendations to return
            
        Returns:
            List of crop recommendations with scores
        """
        try:
            # Prepare features
            features = self.prepare_features(soil_data, env_data)
            
            # Simple scoring based on parameter matching
            # In production, load trained ML model instead
            recommendations = self._calculate_scores(soil_data, env_data)
            
            # Sort by score and get top N
            recommendations.sort(key=lambda x: x['score'], reverse=True)
            
            return recommendations[:top_n]
        except Exception as e:
            raise Exception(f"Error generating recommendations: {str(e)}")
    
    def _calculate_scores(self, soil_data, env_data):
        """Calculate suitability scores for different crops"""
        from advisory.models import Crop
        
        crops = Crop.objects.all()
        recommendations = []
        
        for crop in crops:
            score, tips = self._calculate_crop_score(crop, soil_data, env_data)
            recommendations.append({
                'crop_id': crop.id,
                'crop_name': crop.name,
                'score': score,
                'description': crop.description,
                'improvement_tips': tips
            })
        
        return recommendations
    
    def _calculate_crop_score(self, crop, soil_data, env_data):
        """Calculate suitability score for a specific crop"""
        score = 100.0
        
        # Check temperature match
        temp = env_data.temperature_celsius
        if crop.ideal_temperature_min <= temp <= crop.ideal_temperature_max:
            temp_score = 100
        else:
            temp_diff = min(
                abs(temp - crop.ideal_temperature_min),
                abs(temp - crop.ideal_temperature_max)
            )
            temp_score = max(0, 100 - (temp_diff * 2))
        
        # Check humidity match
        humidity = env_data.humidity_percentage
        if crop.ideal_humidity_min <= humidity <= crop.ideal_humidity_max:
            humidity_score = 100
        else:
            humidity_diff = min(
                abs(humidity - crop.ideal_humidity_min),
                abs(humidity - crop.ideal_humidity_max)
            )
            humidity_score = max(0, 100 - (humidity_diff * 2))
        
        # Check pH match
        ph = soil_data.ph_level
        if crop.ideal_ph_min <= ph <= crop.ideal_ph_max:
            ph_score = 100
        else:
            ph_diff = min(
                abs(ph - crop.ideal_ph_min),
                abs(ph - crop.ideal_ph_max)
            )
            ph_score = max(0, 100 - (ph_diff * 10))
        
        # Average the scores
        final_score = (temp_score + humidity_score + ph_score) / 3
        
        return final_score, self._generate_improvement_tips(crop, soil_data, env_data)

    def _generate_improvement_tips(self, crop, soil_data, env_data):
        """Generate tips to improve growing conditions"""
        tips = []
        
        # pH checks
        if soil_data.ph_level < crop.ideal_ph_min:
            tips.append(f"Soil is too acidic. consider adding lime to raise pH to {crop.ideal_ph_min}.")
        elif soil_data.ph_level > crop.ideal_ph_max:
            tips.append(f"Soil is too alkaline. Consider adding sulfur to lower pH to {crop.ideal_ph_max}.")
            
        # Humidity
        if env_data.humidity_percentage < crop.ideal_humidity_min:
            tips.append("Humidity is low. Mulching can help retain soil moisture.")
        elif env_data.humidity_percentage > crop.ideal_humidity_max:
            tips.append("Humidity is high. Ensure good air circulation and wide spacing.")
            
        # Nitrogen check (mock logic as ideal N is not always in model)
        if hasattr(crop, 'nitrogen_requirement') and soil_data.nitrogen_content < (crop.nitrogen_requirement / 2):
             tips.append(f"Nitrogen levels are low for {crop.name}. Apply nitrogen-rich fertilizer.")

        if not tips:
            tips.append("Conditions are currently optimal for this crop.")
            
        return tips

