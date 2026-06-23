from rest_framework import serializers
from decimal import Decimal
from .models import Box

class ProductInputSerializer(serializers.Serializer):
    """
    Validates dimensional and weight attributes of a product in the incoming request.
    """
    length = serializers.DecimalField(
        max_digits=6, 
        decimal_places=2, 
        min_value=Decimal('0.01'),
        help_text="Product length in centimeters (must be > 0)."
    )
    width = serializers.DecimalField(
        max_digits=6, 
        decimal_places=2, 
        min_value=Decimal('0.01'),
        help_text="Product width in centimeters (must be > 0)."
    )
    height = serializers.DecimalField(
        max_digits=6, 
        decimal_places=2, 
        min_value=Decimal('0.01'),
        help_text="Product height in centimeters (must be > 0)."
    )
    weight = serializers.DecimalField(
        max_digits=6, 
        decimal_places=2, 
        min_value=Decimal('0.01'),
        help_text="Product weight in kilograms (must be > 0)."
    )

class RecommendationRequestSerializer(serializers.Serializer):
    """
    Validates the order recommendations request structure.
    Enforces a non-empty nested products list.
    """
    products = ProductInputSerializer(
        many=True, 
        allow_empty=False,
        help_text="List of products in the customer order (must contain at least one item)."
    )

class BoxSerializer(serializers.ModelSerializer):
    """
    Serializes shipping Box details for the client.
    Exposes volume as a calculated read-only field.
    """
    volume = serializers.ReadOnlyField()

    class Meta:
        model = Box
        fields = (
            "name",
            "internal_length",
            "internal_width",
            "internal_height",
            "maximum_weight_capacity",
            "cost",
            "volume",
        )

class RecommendationResponseSerializer(serializers.Serializer):
    """
    Formats the final recommendation API response envelope.
    """
    success = serializers.BooleanField(help_text="Indicates if the operation was successful and a box was found.")
    box = BoxSerializer(allow_null=True, help_text="The recommended box, or null if no box fits.")
    message = serializers.CharField(max_length=255, help_text="Search result status explanation.")
