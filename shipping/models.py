from django.db import models
from django.core.validators import MinValueValidator
from decimal import Decimal

class Box(models.Model):
    """
    Represents a shipping box configuration available in the warehouse.
    Stores internal dimensions, maximum weight capacity, and unit cost.
    """
    name = models.CharField(
        max_length=255, 
        unique=True,
        help_text="Unique name identifying this shipping box type."
    )
    internal_length = models.DecimalField(
        max_digits=6, 
        decimal_places=2, 
        validators=[MinValueValidator(Decimal('0.01'))],
        help_text="Internal length of the box in centimeters."
    )
    internal_width = models.DecimalField(
        max_digits=6, 
        decimal_places=2, 
        validators=[MinValueValidator(Decimal('0.01'))],
        help_text="Internal width of the box in centimeters."
    )
    internal_height = models.DecimalField(
        max_digits=6, 
        decimal_places=2, 
        validators=[MinValueValidator(Decimal('0.01'))],
        help_text="Internal height of the box in centimeters."
    )
    maximum_weight_capacity = models.DecimalField(
        max_digits=6, 
        decimal_places=2, 
        validators=[MinValueValidator(Decimal('0.01'))],
        help_text="Maximum load capacity of the box in kilograms."
    )
    cost = models.DecimalField(
        max_digits=10, 
        decimal_places=2, 
        validators=[MinValueValidator(Decimal('0.00'))],
        db_index=True,
        help_text="Unit cost of the shipping box."
    )

    class Meta:
        verbose_name_plural = "Boxes"
        ordering = ["cost"]
        constraints = [
            models.CheckConstraint(check=models.Q(internal_length__gt=0), name="box_internal_length_gt_0"),
            models.CheckConstraint(check=models.Q(internal_width__gt=0), name="box_internal_width_gt_0"),
            models.CheckConstraint(check=models.Q(internal_height__gt=0), name="box_internal_height_gt_0"),
            models.CheckConstraint(check=models.Q(maximum_weight_capacity__gt=0), name="box_maximum_weight_capacity_gt_0"),
            models.CheckConstraint(check=models.Q(cost__gte=0), name="box_cost_gte_0"),
        ]

    @property
    def volume(self) -> Decimal:
        """
        Calculates the internal volume of the shipping box in cubic centimeters.
        """
        return self.internal_length * self.internal_width * self.internal_height

    def __str__(self) -> str:
        return f"{self.name} (${self.cost} - Vol: {self.volume:.2f} cm³ - MaxWt: {self.maximum_weight_capacity}kg)"
