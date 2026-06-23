from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .serializers import RecommendationRequestSerializer, RecommendationResponseSerializer
from .services import BoxSelectionService

class BoxRecommendationView(APIView):
    """
    API endpoint that accepts an order payload and returns the optimal shipping box.
    """
    
    def post(self, request, *args, **kwargs) -> Response:
        # Validate request payload
        serializer = RecommendationRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        # Calculate box recommendation
        products = serializer.validated_data["products"]
        recommended_box = BoxSelectionService.recommend_box(products)
        
        # Format response payload dynamically (avoiding redundant response mappings)
        success = recommended_box is not None
        response_data = {
            "success": success,
            "box": recommended_box,
            "message": "Box recommended successfully." if success else "No suitable box found for the order."
        }
            
        output_serializer = RecommendationResponseSerializer(response_data)
        return Response(output_serializer.data, status=status.HTTP_200_OK)
