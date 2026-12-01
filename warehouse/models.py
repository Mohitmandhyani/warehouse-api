from django.db import models
from django.contrib.auth.models import User
class StorageSlot(models.Model):
    location = models.CharField(max_length=3, unique=True)
    row = models.CharField(max_length=1)
    column = models.IntegerField()
    is_transfer_point = models.BooleanField(default=False)

    def __str__(self):
        return self.location


class Pallet(models.Model):
    pallet_number = models.CharField(max_length=100, unique=True)
    barcode = models.CharField(max_length=100, unique=True)
    product_name = models.CharField(max_length=200)
    quantity = models.PositiveIntegerField()
    destination = models.CharField(max_length=200)
    slot = models.OneToOneField(
        StorageSlot,
        on_delete=models.PROTECT,
        related_name="pallet"
    )
    loaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.pallet_number


class OperationHistory(models.Model):
    ACTION_CHOICES = [
        ("LOAD", "Load"),
        ("UNLOAD", "Unload"),
    ]

    action = models.CharField(max_length=10, choices=ACTION_CHOICES)
    pallet_number = models.CharField(max_length=100)
    product_name = models.CharField(max_length=200)
    quantity = models.PositiveIntegerField()
    location = models.CharField(max_length=3)
    performed_by = models.CharField(max_length=150, blank=True)
    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.action} - {self.pallet_number}"


class Shuttle(models.Model):
    shuttle_id = models.CharField(max_length=50, unique=True)
    status = models.CharField(max_length=50, default="Idle")
    battery_level = models.PositiveIntegerField(default=100)

    def __str__(self):
        return self.shuttle_id

class DailyWarehouseSnapshot(models.Model):
    snapshot_date = models.DateField(unique=True)
    occupied_slots = models.PositiveIntegerField(default=0)
    available_slots = models.PositiveIntegerField(default=0)
    total_slots = models.PositiveIntegerField(default=24)

    def __str__(self):
        return f"Warehouse snapshot - {self.snapshot_date}"

class UserProfile(models.Model):
    ROLE_CHOICES = [
        ('Admin', 'Admin'),
        ('Auditor', 'Auditor'),
        ('Technician', 'Technician'),
    ]

    user = models.OneToOneField(User, on_delete=models.CASCADE)
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='Technician')

    def __str__(self):
        return f"{self.user.username} - {self.role}"