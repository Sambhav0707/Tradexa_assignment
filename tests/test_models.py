import pytest
from django.core.exceptions import ValidationError
from django.db.utils import IntegrityError
from decimal import Decimal
from shipping.models import Box

@pytest.mark.django_db
class TestBoxModel:
    """
    Tests checking Box model validation and database-level SQL constraints.
    """

    def test_create_valid_box(self):
        """
        Tests that a valid Box instance saves successfully.
        """
        box = Box.objects.create(
            name="Test Small Box",
            internal_length=Decimal("15.50"),
            internal_width=Decimal("10.00"),
            internal_height=Decimal("12.00"),
            maximum_weight_capacity=Decimal("5.00"),
            cost=Decimal("1.50")
        )
        assert box.pk is not None
        assert box.name == "Test Small Box"
        assert box.internal_length == Decimal("15.50")
        assert box.internal_width == Decimal("10.00")
        assert box.internal_height == Decimal("12.00")
        assert box.maximum_weight_capacity == Decimal("5.00")
        assert box.cost == Decimal("1.50")

    def test_box_volume_calculation(self):
        """
        Asserts that the volume property accurately computes the box volume.
        """
        box = Box(
            name="Volume Box",
            internal_length=Decimal("10.00"),
            internal_width=Decimal("5.00"),
            internal_height=Decimal("3.00"),
            maximum_weight_capacity=Decimal("1.00"),
            cost=Decimal("0.50")
        )
        # volume = 10 * 5 * 3 = 150
        assert box.volume == Decimal("150.00")

    def test_box_string_representation(self):
        """
        Verifies the model string method formatting output.
        """
        box = Box(
            name="Box A",
            internal_length=Decimal("10.00"),
            internal_width=Decimal("10.00"),
            internal_height=Decimal("10.00"),
            maximum_weight_capacity=Decimal("2.50"),
            cost=Decimal("1.25")
        )
        expected_str = "Box A ($1.25 - Vol: 1000.00 cm³ - MaxWt: 2.50kg)"
        assert str(box) == expected_str

    @pytest.mark.parametrize(
        "length,width,height,weight,cost",
        [
            (Decimal("-1.00"), Decimal("10.00"), Decimal("10.00"), Decimal("5.00"), Decimal("1.00")),
            (Decimal("10.00"), Decimal("0.00"), Decimal("10.00"), Decimal("5.00"), Decimal("1.00")),
            (Decimal("10.00"), Decimal("10.00"), Decimal("-5.50"), Decimal("5.00"), Decimal("1.00")),
            (Decimal("10.00"), Decimal("10.00"), Decimal("10.00"), Decimal("-1.00"), Decimal("1.00")),
            (Decimal("10.00"), Decimal("10.00"), Decimal("10.00"), Decimal("5.00"), Decimal("-0.50")),
        ]
    )
    def test_database_check_constraints(self, length, width, height, weight, cost):
        """
        Ensures that database check constraints enforce strictly positive values
        (cost >= 0) at the database layer, raising an IntegrityError on violate.
        """
        with pytest.raises(IntegrityError):
            Box.objects.create(
                name="Invalid Box",
                internal_length=length,
                internal_width=width,
                internal_height=height,
                maximum_weight_capacity=weight,
                cost=cost
            )
