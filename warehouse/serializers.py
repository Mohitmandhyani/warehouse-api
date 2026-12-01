from rest_framework import serializers
from .models import StorageSlot, Pallet, OperationHistory, Shuttle, DailyWarehouseSnapshot


class PalletSerializer(serializers.ModelSerializer):
    slot_location = serializers.CharField(source="slot.location", read_only=True)

    class Meta:
        model = Pallet
        fields = [
            "id",
            "pallet_number",
            "barcode",
            "product_name",
            "quantity",
            "destination",
            "slot",
            "slot_location",
            "loaded_at",
        ]


class StorageSlotSerializer(serializers.ModelSerializer):
    pallet = PalletSerializer(read_only=True)

    class Meta:
        model = StorageSlot
        fields = [
            "id",
            "location",
            "row",
            "column",
            "is_transfer_point",
            "pallet",
        ]


class OperationHistorySerializer(serializers.ModelSerializer):
    class Meta:
        model = OperationHistory
        fields = "__all__"


class ShuttleSerializer(serializers.ModelSerializer):
    class Meta:
        model = Shuttle
        fields = "__all__"

class DailyWarehouseSnapshotSerializer(serializers.ModelSerializer):
    class Meta:
        model = DailyWarehouseSnapshot
        fields = "__all__"