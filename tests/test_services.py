import pytest
from decimal import Decimal
from shipping.models import Box
from shipping.services import BoxSelectionService

@pytest.mark.django_db
class TestBoxSelectionService:
    """
    Unit tests targeting BoxSelectionService logic, helper functions, and tie-breakers.
    """

    @pytest.fixture(autouse=True)
    def setup_boxes(self):
        """
        Creates test box configurations in the DB.
        """
        # Small Box: 10x10x10 cm, Weight cap: 5kg, Cost: $1.50, Vol: 1000 cm³
        self.small_box = Box.objects.create(
            name="Small Box",
            internal_length=Decimal("10.00"),
            internal_width=Decimal("10.00"),
            internal_height=Decimal("10.00"),
            maximum_weight_capacity=Decimal("5.00"),
            cost=Decimal("1.50")
        )
        # Medium Box: 20x20x20 cm, Weight cap: 15kg, Cost: $3.00, Vol: 8000 cm³
        self.medium_box = Box.objects.create(
            name="Medium Box",
            internal_length=Decimal("20.00"),
            internal_width=Decimal("20.00"),
            internal_height=Decimal("20.00"),
            maximum_weight_capacity=Decimal("15.00"),
            cost=Decimal("3.00")
        )
        # Medium Box Alt (Tie-breaker test case):
        # Same cost ($3.00), larger volume (20x30x20 = 12000 cm³), same weight cap.
        self.medium_box_alt = Box.objects.create(
            name="Medium Box Large Vol",
            internal_length=Decimal("20.00"),
            internal_width=Decimal("30.00"),
            internal_height=Decimal("20.00"),
            maximum_weight_capacity=Decimal("15.00"),
            cost=Decimal("3.00")
        )
        # Heavy Small Box (Tie-breaker test case):
        # Expensive cost ($4.00), small dimensions (10x10x10), high capacity (25kg)
        self.heavy_small_box = Box.objects.create(
            name="Heavy Small Box",
            internal_length=Decimal("10.00"),
            internal_width=Decimal("10.00"),
            internal_height=Decimal("10.00"),
            maximum_weight_capacity=Decimal("25.00"),
            cost=Decimal("4.00")
        )

    def test_recommend_box_empty_input(self):
        """
        Ensures sending an empty product list returns None immediately.
        """
        assert BoxSelectionService.recommend_box([]) is None

    def test_recommend_box_single_item_fits_smallest(self):
        """
        Tests that the cheapest/smallest box matching the criteria is selected.
        """
        products = [
            {"length": Decimal("5.00"), "width": Decimal("5.00"), "height": Decimal("5.00"), "weight": Decimal("1.00")}
        ]
        recommended = BoxSelectionService.recommend_box(products)
        assert recommended == self.small_box

    def test_recommend_box_rotational_fit(self):
        """
        Verifies that products are rotated to fit (dimensions sorted in ascending order).
        Product [10.00, 5.00, 2.00] should fit inside Box [2.00, 5.00, 10.00].
        """
        products = [
            {"length": Decimal("10.00"), "width": Decimal("5.00"), "height": Decimal("2.00"), "weight": Decimal("1.00")}
        ]
        # Our small box is 10x10x10. It fits.
        # Let's verify by testing custom box configurations
        narrow_box = Box.objects.create(
            name="Narrow Box",
            internal_length=Decimal("2.00"),
            internal_width=Decimal("5.00"),
            internal_height=Decimal("10.00"),
            maximum_weight_capacity=Decimal("5.00"),
            cost=Decimal("1.20")  # Cheaper than small box
        )
        recommended = BoxSelectionService.recommend_box(products)
        assert recommended == narrow_box

    def test_recommend_box_exceeds_weight_capacity(self):
        """
        Verifies that a box is skipped if the combined product weight exceeds its limits,
        selecting a more expensive box with sufficient capacity.
        """
        # Product fits dimensionally in Small Box (10x10x10) but weight is 6kg (cap is 5kg).
        # It must fall back to Heavy Small Box (cost $4.00) or Medium Box (cost $3.00).
        # Since Medium Box is cheaper than Heavy Small Box ($3.00 < $4.00), it should pick Medium Box.
        products = [
            {"length": Decimal("5.00"), "width": Decimal("5.00"), "height": Decimal("5.00"), "weight": Decimal("6.00")}
        ]
        recommended = BoxSelectionService.recommend_box(products)
        assert recommended == self.medium_box

    def test_recommend_box_weight_limit_heavy_small(self):
        """
        Verifies selection of a heavy box when dimensions are small but weight is extremely high.
        """
        # Product fits dimensionally in Small Box (10x10x10) but weight is 20kg (cap is 5kg).
        # Medium box cap is 15kg. Heavy Small box cap is 25kg (cost $4.00).
        # It must select Heavy Small Box.
        products = [
            {"length": Decimal("5.00"), "width": Decimal("5.00"), "height": Decimal("5.00"), "weight": Decimal("20.00")}
        ]
        recommended = BoxSelectionService.recommend_box(products)
        assert recommended == self.heavy_small_box

    def test_recommend_box_exceeds_dimensions(self):
        """
        Ensures that boxes that do not fit the dimensions of all products are skipped.
        """
        # Product weight is 1.00kg (fits all), but length is 15cm (exceeds small box 10cm).
        # It must select Medium Box.
        products = [
            {"length": Decimal("15.00"), "width": Decimal("5.00"), "height": Decimal("5.00"), "weight": Decimal("1.00")}
        ]
        recommended = BoxSelectionService.recommend_box(products)
        assert recommended == self.medium_box

    def test_recommend_box_volume_tie_breaker(self):
        """
        Verifies tie-breaking logic. If two boxes have the same cheapest cost ($3.00),
        select the one with the smallest volume (Medium Box: 8000 cm³ vs Medium Box Large Vol: 12000 cm³).
        """
        # Product exceeds Small Box dimensions. Matches both Medium Box and Medium Box Large Vol.
        products = [
            {"length": Decimal("12.00"), "width": Decimal("12.00"), "height": Decimal("12.00"), "weight": Decimal("1.00")}
        ]
        recommended = BoxSelectionService.recommend_box(products)
        assert recommended == self.medium_box  # Smaller volume chosen

    def test_recommend_box_no_matching_box(self):
        """
        Ensures None is returned when no box fits either dimensionally or by weight limit.
        """
        # Product exceeds Large/Medium Box dimensions.
        products = [
            {"length": Decimal("100.00"), "width": Decimal("100.00"), "height": Decimal("100.00"), "weight": Decimal("1.00")}
        ]
        assert BoxSelectionService.recommend_box(products) is None
