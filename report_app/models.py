from django.db import models
from django.contrib.auth.models import User
from django.dispatch import receiver

class Issue(models.Model):
    CATEGORY_CHOICES = [
        ('garbage', 'Garbage Dump'),
        ('plastic', 'Plastic Waste'),
        ('water_leak', 'Water Leakage'),
        ('sewage', 'Sewage Overflow'),
        ('contaminated_water', 'Contaminated Water'),
        ('tree_damage', 'Tree Damage'),
        ('tree_cutting', 'Illegal Tree Cutting'),
        ('pollution', 'Pollution Source'),
        ('animal_threat', 'Animal Threat'),
        ('injured_animal', 'Injured Animals'),
        ('road_damage', 'Road Damage'),
        ('street_light', 'Street Light Fault'),
        ('electric_hazard', 'Electricity Hazard'),
        ('flooding', 'Flooding'),
        ('air_quality', 'Air Quality Issue'),
        ('other', 'Other'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE)
    category = models.CharField(max_length=25, choices=CATEGORY_CHOICES)
    description = models.TextField()
    image = models.ImageField(upload_to='issues/')
    location = models.CharField(max_length=255)
    status = models.CharField(max_length=20, default='Pending')
    created_at = models.DateTimeField(auto_now_add=True)
    
    # Geolocation fields
    latitude = models.FloatField(default=19.0760, null=True, blank=True)
    longitude = models.FloatField(default=73.0077, null=True, blank=True)
    
    # AI Classification
    ai_label = models.CharField(max_length=100, null=True, blank=True)
    ai_confidence = models.FloatField(default=0.0, null=True, blank=True)

    def __str__(self):
        return f"{self.category} - {self.location}"


class IssueStatusLog(models.Model):
    """Track status changes for each issue"""
    issue = models.ForeignKey(Issue, on_delete=models.CASCADE, related_name='status_logs')
    status = models.CharField(max_length=20)
    note = models.TextField(blank=True, null=True)
    updated_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-updated_at']

    def __str__(self):
        return f"{self.issue.id} - {self.status}"

class StatusUpdate(models.Model):
    issue = models.ForeignKey(Issue, on_delete=models.CASCADE)
    status = models.CharField(max_length=20)
    note = models.TextField(blank=True, null=True)
    updated_at = models.DateTimeField(auto_now_add=True)


from django.db.models.signals import post_save

class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    points = models.IntegerField(default=0)
    photo = models.ImageField(upload_to='profile_photos/', default='default.png')
    is_admin = models.BooleanField(default=False)   # ADD THIS


    def __str__(self):
        return f"{self.user.username} - {self.points} points"


@receiver(post_save, sender=User)
def create_profile(sender, instance, created, **kwargs):
    if created:
        UserProfile.objects.create(user=instance)
    else:
        # For existing users, create profile if missing
        if not hasattr(instance, 'userprofile'):
            UserProfile.objects.create(user=instance)


@receiver(post_save, sender=Issue)
def reward_points_on_completion(sender, instance, **kwargs):
    if instance.status == "Completed":
        profile = instance.user.userprofile
        profile.points += 10
        profile.save()