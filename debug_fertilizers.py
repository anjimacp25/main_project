
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'agriculture_system.settings')
django.setup()

from advisory.models import Fertilizer, Crop, Farmer

def check_data():
    print("Checking Crops...")
    wheat = Crop.objects.filter(name__icontains='Wheat').first()
    if wheat:
        print(f"Wheat found: ID={wheat.id}")
        print(f"  Requirements: N={wheat.nitrogen_requirement}, P={wheat.phosphorus_requirement}, K={wheat.potassium_requirement}")
    else:
        print("Wheat not found!")

    print("\nChecking Fertilizers...")
    fertilizers = Fertilizer.objects.all()
    print(f"Total Fertilizers: {fertilizers.count()}")
    for f in fertilizers:
        print(f"  {f.name} (N={f.nitrogen_content}, P={f.phosphorus_content}, K={f.potassium_content})")
        print(f"    Suitable Crops: {[c.name for c in f.suitable_crops.all()]}")

    if wheat and fertilizers.exists():
        matching = Fertilizer.objects.filter(suitable_crops=wheat)
        print(f"\nFertilizers suitable for Wheat: {matching.count()}")
        for m in matching:
            print(f"  - {m.name}")

if __name__ == "__main__":
    check_data()
