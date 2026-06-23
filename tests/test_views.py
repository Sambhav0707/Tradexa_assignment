import pytest
from rest_framework import status
from rest_framework.test import APIClient
from decimal import Decimal
from django.urls import reverse
from shipping.models import Box

@pytest.mark.django_db
class TestBoxRecommendationView:
    """
    Integration tests for BoxRecommendationView API endpoints.
    """

    @pytest.fixture(autouse=True)
    def setup_client_and_data(self):
        self.client = APIClient()
        self.url = reverse("shipping:recommend_box")

        # Set up a few boxes in DB
        self.small_box = Box.objects.create(
            name="Small Box",
            internal_length=Decimal("10.00"),
            internal_width=Decimal("10.00"),
            internal_height=Decimal("10.00"),
            maximum_weight_capacity=Decimal("5.00"),
            cost=Decimal("1.50")
        )
        self.medium_box = Box.objects.create(
            name="Medium Box",
            internal_length=Decimal("20.00"),
            internal_width=Decimal("20.00"),
            internal_height=Decimal("20.00"),
            maximum_weight_capacity=Decimal("15.00"),
            cost=Decimal("3.00")
        )

    def test_api_recommendation_success_box_found(self):
        """
        Tests API successfully recommends Box and maps parameters correctly.
        """
        payload = {
            "products": [
                {"length": "5.00", "width": "5.00", "height": "5.00", "weight": "1.00"}
            ]
        }
        response = self.client.post(self.url, payload, format="json")
        assert response.status_code == status.HTTP_200_OK
        data = response.data
        assert data["success"] is True
        assert data["message"] == "Box recommended successfully."
        assert data["box"]["name"] == "Small Box"
        assert data["box"]["cost"] == "1.50"
        assert data["box"]["volume"] == 1000.0

    def test_api_recommendation_success_no_box_found(self):
        """
        Tests API succeeds with success=False and box=null when no suitable box fits.
        """
        payload = {
            "products": [
                {"length": "100.00", "width": "100.00", "height": "100.00", "weight": "1.00"}
            ]
        }
        response = self.client.post(self.url, payload, format="json")
        assert response.status_code == status.HTTP_200_OK
        data = response.data
        assert data["success"] is False
        assert data["box"] is None
        assert data["message"] == "No suitable box found for the order."

    def test_api_recommendation_tie_breaker(self):
        """
        Verifies that full request-response integration resolves tie-breakers correctly.
        Loads another box with identical cost to medium_box but smaller volume:
        - Box C: 15x15x15 = 3375 cm³, Cost $3.00, Weight Cap: 15.00
        Medium Box: 20x20x20 = 8000 cm³, Cost $3.00, Weight Cap: 15.00
        Should select Box C (smaller volume, same cost).
        """
        box_c = Box.objects.create(
            name="Box C",
            internal_length=Decimal("15.00"),
            internal_width=Decimal("15.00"),
            internal_height=Decimal("15.00"),
            maximum_weight_capacity=Decimal("15.00"),
            cost=Decimal("3.00")
        )
        
        # Product needs box larger than 10x10x10. Fits Box C and Medium Box.
        payload = {
            "products": [
                {"length": "12.00", "width": "12.00", "height": "12.00", "weight": "1.00"}
            ]
        }
        response = self.client.post(self.url, payload, format="json")
        assert response.status_code == status.HTTP_200_OK
        data = response.data
        assert data["success"] is True
        assert data["box"]["name"] == "Box C"  # Tie resolved correctly

    def test_api_validation_error_empty_products(self):
        """
        Asserts that sending empty product list returns 400 Bad Request.
        """
        payload = {"products": []}
        response = self.client.post(self.url, payload, format="json")
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert "products" in response.data

    def test_api_validation_error_negative_values(self):
        """
        Asserts that sending negative values results in 400 validation error.
        """
        payload = {
            "products": [
                {"length": "-5.00", "width": "5.00", "height": "5.00", "weight": "1.00"}
            ]
        }
        response = self.client.post(self.url, payload, format="json")
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert "products" in response.data

    def test_api_validation_error_missing_fields(self):
        """
        Asserts that sending payloads with missing keys returns 400.
        """
        payload = {
            "products": [
                {"width": "5.00", "height": "5.00", "weight": "1.00"}  # missing length
            ]
        }
        response = self.client.post(self.url, payload, format="json")
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert "products" in response.data
