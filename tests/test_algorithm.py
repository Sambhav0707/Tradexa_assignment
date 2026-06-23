import pytest
from decimal import Decimal
from shipping.models import Box
from shipping.services import BoxSelectionService

@pytest.mark.django_db
class TestRecommendationAlgorithm:
    """
    Tests focused on boundary values, extreme dimensions, precision, and order constraints.
    """

    @pytest.fixture(autouse=True)
    def setup_boxes(self):
        """
        Populate sample boxes with boundary capacities.
        """
        # Box A: 10.01 x 10.01 x 10.01 cm, capacity 1.01 kg, cost $1.00
        self.box_a = Box.objects.create(
            name="Box A",
            internal_length=Decimal("10.01"),
            internal_width=Decimal("10.01"),
            internal_height=Decimal("10.01"),
            maximum_weight_capacity=Decimal("1.01"),
            cost=Decimal("1.00")
        )
        # Box B: 10.00 x 10.00 x 10.00 cm, capacity 1.00 kg, cost $0.99
        self.box_b = Box.objects.create(
            name="Box B",
            internal_length=Decimal("10.00"),
            internal_width=Decimal("10.00"),
            internal_height=Decimal("10.00"),
            maximum_weight_capacity=Decimal("1.00"),
            cost=Decimal("0.99")
        )

    def test_exact_dimension_boundary_match(self):
        """
        Ensures that a product with dimensions matching a box exactly (boundary value) is accepted.
        Product [10.00, 10.00, 10.00], weight 1.00 fits in Box B (10.00 x 10.00 x 10.00, capacity 1.00).
        """
        products = [
            {"length": Decimal("10.00"), "width": Decimal("10.00"), "height": Decimal("10.00"), "weight": Decimal("1.00")}
        ]
        recommended = BoxSelectionService.recommend_box(products)
        assert recommended == self.box_b

    def test_fractional_exceedance_dimensions(self):
        """
        Ensures that a product with even a microscopic fractional dimension exceedance is rejected.
        Product [10.001, 10.00, 10.00] should not fit in Box B (10.00).
        It must select Box A (10.01).
        """
        products = [
            {"length": Decimal("10.001"), "width": Decimal("10.00"), "height": Decimal("10.00"), "weight": Decimal("1.00")}
        ]
        recommended = BoxSelectionService.recommend_box(products)
        assert recommended == self.box_a

    def test_fractional_exceedance_weight(self):
        """
        Ensures that a combined product weight exceeding capacity by even 0.01 kg is rejected.
        Products combined weight = 1.01 kg.
        Box B maximum capacity = 1.00 kg.
        Should fall back to Box A (capacity 1.01).
        """
        products = [
            {"length": Decimal("5.00"), "width": Decimal("5.00"), "height": Decimal("5.00"), "weight": Decimal("0.51")},
            {"length": Decimal("5.00"), "width": Decimal("5.00"), "height": Decimal("5.00"), "weight": Decimal("0.50")}
        ]
        recommended = BoxSelectionService.recommend_box(products)
        assert recommended == self.box_a
