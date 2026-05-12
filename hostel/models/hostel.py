from django.db import models
from .category import Category
from .owner import Owner
from .amenities import Amenity
class Hostel(models.Model):

    name=models.CharField(max_length=50)
    rent=models.IntegerField(default=0)
    description=models.CharField(max_length=300,default=0)
    image=models.ImageField(upload_to='uploads/hostelimg/')
    address=models.CharField(max_length=50)
    category = models.ForeignKey(Category, on_delete=models.CASCADE)
    owner = models.ForeignKey(
        Owner,
        on_delete=models.CASCADE,
        related_name="hostels"
    )
    amenities = models.ManyToManyField(Amenity,blank=True)
    latitude = models.FloatField(null=True, blank=True)
    longitude = models.FloatField(null=True, blank=True)
    is_recommended = models.BooleanField(default=False)


    @staticmethod
    def get_all_hostels():
        return Hostel.objects.all()

    @staticmethod
    def get_all_hostels_by_category(category_id):
        if category_id:
            return Hostel.objects.filter(category=category_id)
        else:
            return Hostel.get_all_hostels()