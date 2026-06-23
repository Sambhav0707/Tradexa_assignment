from django.urls import path
from .views import BoxRecommendationView

app_name = "shipping"

urlpatterns = [
    path("shipping/recommend/", BoxRecommendationView.as_view(), name="recommend_box"),
]
