from django.db import transaction
from datetime import timedelta
from django.utils import timezone
from django.contrib.auth.models import User
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from .permissions import IsAdmin, IsAdminOrTechnician
from .models import (
    StorageSlot,
    Pallet,
    OperationHistory,
    Shuttle,
    DailyWarehouseSnapshot,
    UserProfile,
)
from .serializers import (
    StorageSlotSerializer,
    ShuttleSerializer,
    OperationHistorySerializer,
    DailyWarehouseSnapshotSerializer,
)


def record_daily_snapshot():
    today = timezone.localdate()

    total_slots = StorageSlot.objects.filter(
        is_transfer_point=False
    ).count()

    occupied_slots = Pallet.objects.count()
    available_slots = total_slots - occupied_slots

    DailyWarehouseSnapshot.objects.update_or_create(
        snapshot_date=today,
        defaults={
            "occupied_slots": occupied_slots,
            "available_slots": available_slots,
            "total_slots": total_slots,
        },
    )


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def warehouse_map(request):
    slots = StorageSlot.objects.all().order_by("row", "column")
    serializer = StorageSlotSerializer(slots, many=True)
    return Response(serializer.data)


@api_view(["POST"])
@permission_classes([IsAdminOrTechnician])
def load_pallet(request):
    required_fields = [
        "pallet_number",
        "barcode",
        "product_name",
        "quantity",
        "destination",
        "location",
    ]

    for field in required_fields:
        if field not in request.data or str(request.data[field]).strip() == "":
            return Response(
                {"error": f"Missing field: {field}"},
                status=status.HTTP_400_BAD_REQUEST,
            )

    try:
        quantity = int(request.data["quantity"])

        if quantity <= 0:
            return Response(
                {"error": "Quantity must be greater than zero."},
                status=status.HTTP_400_BAD_REQUEST,
            )

    except (TypeError, ValueError):
        return Response(
            {"error": "Quantity must be a valid integer."},
            status=status.HTTP_400_BAD_REQUEST,
        )

    pallet_number = str(request.data["pallet_number"]).strip()
    barcode = str(request.data["barcode"]).strip()
    product_name = str(request.data["product_name"]).strip()
    destination = str(request.data["destination"]).strip()
    location = str(request.data["location"]).strip().upper()

    if Pallet.objects.filter(pallet_number=pallet_number).exists():
        return Response(
            {"error": "Pallet number already exists."},
            status=status.HTTP_400_BAD_REQUEST,
        )

    if Pallet.objects.filter(barcode=barcode).exists():
        return Response(
            {"error": "Barcode already exists."},
            status=status.HTTP_400_BAD_REQUEST,
        )

    try:
        slot = StorageSlot.objects.get(location=location)

    except StorageSlot.DoesNotExist:
        return Response(
            {"error": "Invalid storage location."},
            status=status.HTTP_404_NOT_FOUND,
        )

    if slot.is_transfer_point:
        return Response(
            {"error": "The transfer point cannot store pallets."},
            status=status.HTTP_400_BAD_REQUEST,
        )

    if Pallet.objects.filter(slot=slot).exists():
        return Response(
            {"error": f"Location {location} is already occupied."},
            status=status.HTTP_400_BAD_REQUEST,
        )

    with transaction.atomic():
        pallet = Pallet.objects.create(
            pallet_number=pallet_number,
            barcode=barcode,
            product_name=product_name,
            quantity=quantity,
            destination=destination,
            slot=slot,
        )

        OperationHistory.objects.create(
            action="LOAD",
            pallet_number=pallet.pallet_number,
            product_name=pallet.product_name,
            quantity=pallet.quantity,
            location=slot.location,
            performed_by=request.user.username,
        )

    record_daily_snapshot()

    return Response(
        {
            "message": "Pallet loaded successfully.",
            "location": slot.location,
            "pallet_number": pallet.pallet_number,
        },
        status=status.HTTP_201_CREATED,
    )


@api_view(["POST"])
@permission_classes([IsAdminOrTechnician])
def unload_pallet(request):
    location = request.data.get("location")

    if not location:
        return Response(
            {"error": "Location is required."},
            status=status.HTTP_400_BAD_REQUEST,
        )

    location = str(location).strip().upper()

    try:
        slot = StorageSlot.objects.get(location=location)

    except StorageSlot.DoesNotExist:
        return Response(
            {"error": "Invalid location."},
            status=status.HTTP_404_NOT_FOUND,
        )

    if slot.is_transfer_point:
        return Response(
            {"error": "The transfer point cannot be used as a storage slot."},
            status=status.HTTP_400_BAD_REQUEST,
        )

    try:
        pallet = slot.pallet

    except Pallet.DoesNotExist:
        return Response(
            {"error": "No pallet found at this location."},
            status=status.HTTP_400_BAD_REQUEST,
        )

    with transaction.atomic():
        OperationHistory.objects.create(
            action="UNLOAD",
            pallet_number=pallet.pallet_number,
            product_name=pallet.product_name,
            quantity=pallet.quantity,
            location=slot.location,
            performed_by=request.user.username,
        )

        pallet.delete()

        record_daily_snapshot()

    return Response(
        {"message": f"Pallet unloaded from {location}."},
        status=status.HTTP_200_OK,
    )


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def shuttle_status(request):
    shuttles = Shuttle.objects.all()
    serializer = ShuttleSerializer(shuttles, many=True)
    return Response(serializer.data)


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def operation_history(request):
    history = OperationHistory.objects.all().order_by("-timestamp")
    serializer = OperationHistorySerializer(history, many=True)
    return Response(serializer.data)


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def occupancy_history(request):
    today = timezone.localdate()

    record_daily_snapshot()

    start_date = today - timedelta(days=6)

    snapshots = DailyWarehouseSnapshot.objects.filter(
        snapshot_date__range=(start_date, today)
    ).order_by("snapshot_date")

    serializer = DailyWarehouseSnapshotSerializer(
        snapshots, many=True
    )

    return Response(serializer.data)

@api_view(["GET", "POST", "PATCH"])
@permission_classes([IsAdmin])
def user_management(request):
    if request.method == "GET":
        users = User.objects.all().order_by("username")

        data = []
        for user in users:
            try:
                role = user.userprofile.role
            except UserProfile.DoesNotExist:
                role = "Unassigned"

            data.append({
                "id": user.id,
                "username": user.username,
                "email": user.email,
                "role": role,
                "is_active": user.is_active,
            })

        return Response(data)
        # PATCH: Update an existing user's role or active status
    if request.method == "PATCH":
        user_id = request.data.get("id")

        if not user_id:
            return Response(
                {"error": "User ID is required."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            user = User.objects.get(id=user_id)
        except User.DoesNotExist:
            return Response(
                {"error": "User not found."},
                status=status.HTTP_404_NOT_FOUND,
            )

        allowed_roles = ["Admin", "Auditor", "Technician"]

                # Prevent removing the last active Admin
        current_admin_count = UserProfile.objects.filter(
            role="Admin",
            user__is_active=True,
        ).count()

        if user.userprofile.role == "Admin" and user.is_active:
            if "role" in request.data and request.data["role"] != "Admin":
                if current_admin_count <= 1:
                    return Response(
                        {"error": "Cannot remove the last active Admin."},
                        status=status.HTTP_400_BAD_REQUEST,
                    )

            if "is_active" in request.data and request.data["is_active"] is False:
                if current_admin_count <= 1:
                    return Response(
                        {"error": "Cannot deactivate the last active Admin."},
                        status=status.HTTP_400_BAD_REQUEST,
                    )

        # Validate role before changing anything
        if "role" in request.data:
            if request.data["role"] not in allowed_roles:
                return Response(
                    {"error": "Invalid role."},
                    status=status.HTTP_400_BAD_REQUEST,
                )

            # Prevent changing your own role
            if user.id == request.user.id:
                return Response(
                    {"error": "You cannot change your own role."},
                    status=status.HTTP_400_BAD_REQUEST,
                )

        # Validate active status
        if "is_active" in request.data:
            if not isinstance(request.data["is_active"], bool):
                return Response(
                    {"error": "is_active must be true or false."},
                    status=status.HTTP_400_BAD_REQUEST,
                )

            # Prevent deactivating your own account
            if user.id == request.user.id and request.data["is_active"] is False:
                return Response(
                    {"error": "You cannot deactivate your own account."},
                    status=status.HTTP_400_BAD_REQUEST,
                )

        # Apply changes only after validation
        if "is_active" in request.data:
            user.is_active = request.data["is_active"]
            user.save()

        if "role" in request.data:
            profile, _ = UserProfile.objects.get_or_create(
                user=user,
                defaults={"role": request.data["role"]},
            )
            profile.role = request.data["role"]
            profile.save()

        try:
            role = user.userprofile.role
        except UserProfile.DoesNotExist:
            role = "Unassigned"

        return Response({
            "id": user.id,
            "username": user.username,
            "email": user.email,
            "role": role,
            "is_active": user.is_active,
        })
    # POST: Create a new user
    username = request.data.get("username", "").strip()
    email = request.data.get("email", "").strip()
    password = request.data.get("password", "")
    role = request.data.get("role", "Technician")

    allowed_roles = ["Admin", "Auditor", "Technician"]

    if not username or not password:
        return Response(
            {"error": "Username and password are required."},
            status=status.HTTP_400_BAD_REQUEST,
        )

    if role not in allowed_roles:
        return Response(
            {"error": "Invalid role."},
            status=status.HTTP_400_BAD_REQUEST,
        )

    if len(password) < 8:
        return Response(
            {"error": "Password must be at least 8 characters."},
            status=status.HTTP_400_BAD_REQUEST,
        )

    if User.objects.filter(username=username).exists():
        return Response(
            {"error": "Username already exists."},
            status=status.HTTP_400_BAD_REQUEST,
        )

    user = User.objects.create_user(
        username=username,
        email=email,
        password=password,
    )

    UserProfile.objects.create(
        user=user,
        role=role,
    )

    return Response(
        {
            "id": user.id,
            "username": user.username,
            "email": user.email,
            "role": role,
            "is_active": user.is_active,
        },
        status=status.HTTP_201_CREATED,
    )