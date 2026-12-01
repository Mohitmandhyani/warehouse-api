import os
from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from warehouse.models import (
    StorageSlot,
    Pallet,
    OperationHistory,
    Shuttle,
    DailyWarehouseSnapshot,
    UserProfile,
)


class Command(BaseCommand):
    help = "Create reproducible warehouse demo data and evaluator accounts."

    def handle(self, *args, **options):
        # Create warehouse slots (A1 is the transfer point; B1-E5 are storage)
        for row in "ABCDE":
            for column in range(1, 6):
                location = f"{row}{column}"
                StorageSlot.objects.get_or_create(
                    location=location,
                    defaults={
                        "row": row,
                        "column": column,
                        "is_transfer_point": location == "A1",
                    },
                )

        # Create or update demo accounts using environment variables
        accounts = [
            ("EVAL_ADMIN_USERNAME", "EVAL_ADMIN_PASSWORD", "Admin"),
            ("EVAL_AUDITOR_USERNAME", "EVAL_AUDITOR_PASSWORD", "Auditor"),
            ("EVAL_TECHNICIAN_USERNAME", "EVAL_TECHNICIAN_PASSWORD", "Technician"),
        ]

        for username_env, password_env, role in accounts:
            username = os.environ.get(username_env, "").strip()
            password = os.environ.get(password_env, "")

            if not username or not password:
                self.stdout.write(
                    self.style.WARNING(
                        f"Skipping {role} account: set {username_env} and {password_env}."
                    )
                )
                continue

            user, created = User.objects.get_or_create(username=username)
            user.set_password(password)
            user.is_active = True
            user.save()

            profile, _ = UserProfile.objects.get_or_create(user=user)
            profile.role = role
            profile.save()

            self.stdout.write(
                self.style.SUCCESS(f"{role} account {'created' if created else 'updated'}.")
            )

        # Create shuttle
        Shuttle.objects.get_or_create(
            shuttle_id="SHUTTLE-01",
            defaults={"status": "Idle", "battery_level": 100},
        )

        # Create sample pallets in slots, excluding A1
        sample_data = [
            ("PAL-1001", "BC-1001", "Industrial Motor", 12, "Mumbai"),
            ("PAL-1002", "BC-1002", "Steel Components", 24, "Pune"),
            ("PAL-1003", "BC-1003", "Electrical Parts", 8, "Delhi"),
            ("PAL-1004", "BC-1004", "Safety Equipment", 16, "Chennai"),
            ("PAL-1005", "BC-1005", "Hydraulic Tools", 10, "Hyderabad"),
            ("PAL-1006", "BC-1006", "Machine Bearings", 20, "Bengaluru"),
        ]

        for index, data in enumerate(sample_data, start=1):
            pallet_number, barcode, product_name, quantity, destination = data
            slot_location = ["B1", "B2", "B3", "B4", "B5", "C1"][index - 1]

            slot = StorageSlot.objects.get(location=slot_location)
            pallet, created = Pallet.objects.get_or_create(
                pallet_number=pallet_number,
                defaults={
                    "barcode": barcode,
                    "product_name": product_name,
                    "quantity": quantity,
                    "destination": destination,
                    "slot": slot,
                },
            )

            if created:
                OperationHistory.objects.create(
                    action="LOAD",
                    pallet_number=pallet_number,
                    product_name=product_name,
                    quantity=quantity,
                    location=slot_location,
                    performed_by="seed",
                )

        # Create today's occupancy snapshot
        occupied = Pallet.objects.count()
        total = StorageSlot.objects.exclude(is_transfer_point=True).count()
        available = max(total - occupied, 0)

        DailyWarehouseSnapshot.objects.update_or_create(
            snapshot_date=__import__("datetime").date.today(),
            defaults={
                "occupied_slots": occupied,
                "available_slots": available,
                "total_slots": total,
            },
        )

        self.stdout.write(self.style.SUCCESS("Warehouse seed data completed."))