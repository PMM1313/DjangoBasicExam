
from rest_framework import serializers

from .models import Equipment


class EquipmentSerializer(serializers.ModelSerializer):

    category_name = serializers.CharField(
        source="category.name",
        read_only=True,
    )

    supplier_names = serializers.StringRelatedField(
        source="suppliers",
        many=True,
        read_only=True,
    )

    class Meta:
        model = Equipment

        fields = [
            "id",
            "name",
            "serial_number",
            "category",
            "category_name",
            "quantity",
            "minimum_stock",
            "unit_price",
            "suppliers",
            "supplier_names",
            "is_low_stock",
        ]

        read_only_fields = [
            "id",
            "quantity",
            "is_low_stock",
        ]
