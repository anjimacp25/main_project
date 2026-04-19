"""
Fertilizer Recommender System
Calculates nutrient deficits and suggests appropriate fertilizers
"""

class FertilizerRecommender:
    """System to recommend fertilizers based on soil and crop data"""
    
    def recommend(self, soil_data, crop):
        """
        Recommend fertilizer based on soil nutrients and crop requirements
        
        Args:
            soil_data: SoilParameters instance
            crop: Crop instance
            
        Returns:
            Fertilizer instance or None
        """
        from advisory.models import Fertilizer
        
        # Calculate deficits
        n_deficit = max(0, crop.nitrogen_requirement - soil_data.nitrogen_content)
        p_deficit = max(0, crop.phosphorus_requirement - soil_data.phosphorus_content)
        k_deficit = max(0, crop.potassium_requirement - soil_data.potassium_content)
        
        if n_deficit == 0 and p_deficit == 0 and k_deficit == 0:
            return None
            
        # Find best matching fertilizer
        # This is a simplified logic: find fertilizer that covers the largest deficit
        # In a real system, this would be an optimization problem (minimize cost/mix fertilizers)
        
        fertilizers = Fertilizer.objects.filter(suitable_crops=crop)
        
        best_fertilizer = None
        best_score = -1
        
        for fert in fertilizers:
            score = 0
            if n_deficit > 0:
                score += fert.nitrogen_content
            if p_deficit > 0:
                score += fert.phosphorus_content
            if k_deficit > 0:
                score += fert.potassium_content
                
            if score > best_score:
                best_score = score
                best_fertilizer = fert
                
        return best_fertilizer
