from django.core.management.base import BaseCommand
from warehouse.models import StorageSlot, Shuttle


class Command(BaseCommand):
    help = "Initialize warehouse storage slots and shuttle"

    def handle(self, *args, **kwargs):
        rows = ["A", "B", "C", "D", "E"]

        for row in rows:
            for column in range(1, 6):
                location = f"{row}{column}"

                StorageSlot.objects.update_or_create(
                    location=location,
                    defaults={
                        "row": row,
                        "column": column,
                        "is_transfer_point": location == "A1",
                    },
                )

        Shuttle.objects.update_or_create(
            shuttle_id="SH-01",
            defaults={
                "status": "Idle",
                "battery_level": 100,
            },
        )

        self.stdout.write(
            self.style.SUCCESS(
                "Warehouse initialized with 25 locations (A1 transfer point) and shuttle SH-01."
            )
        )