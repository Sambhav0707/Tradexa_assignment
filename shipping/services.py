from decimal import Decimal
from typing import List, Dict, Optional
from .models import Box

class BoxSelectionService:
    """
    Service handling selection of the optimal shipping box for orders.
    
    Time Complexity: O(B * P) where B is the number of boxes in the DB
    and P is the number of products in the order payload.
    Space Complexity: O(P + C) where C is the number of valid candidate boxes.
    """

    @classmethod
    def recommend_box(cls, products_data: List[Dict[str, Decimal]]) -> Optional[Box]:
        """
        Recommends the cheapest box that accommodates all products.
        Ties are broken by selecting the box with the smallest internal volume.
        """
        if not products_data:
            return None

        # 1. Normalize and pre-calculate product attributes
        normalized_products = cls._normalize_product_dimensions(products_data)
        total_weight = cls._calculate_total_weight(products_data)

        # 2. Query candidates from DB. Relying on Box.Meta.ordering = ["cost"]
        # for cheapest-first sequence.
        boxes = Box.objects.all()
        valid_candidates = []

        # 3. Filter candidates
        for box in boxes:
            if box.maximum_weight_capacity < total_weight:
                continue

            if cls._box_fits_products(box, normalized_products):
                valid_candidates.append(box)

        # 4. Choose best candidate among matches
        return cls._select_best_candidate(valid_candidates)

    @staticmethod
    def _normalize_product_dimensions(products_data: List[Dict[str, Decimal]]) -> List[List[Decimal]]:
        """
        Extracts and sorts dimensions for each product (ascending) to handle rotation.
        """
        return [
            sorted([prod["length"], prod["width"], prod["height"]])
            for prod in products_data
        ]

    @staticmethod
    def _calculate_total_weight(products_data: List[Dict[str, Decimal]]) -> Decimal:
        """
        Sums the weights of all items in the order.
        """
        return sum(prod["weight"] for prod in products_data)

    @staticmethod
    def _box_fits_products(box: Box, normalized_products: List[List[Decimal]]) -> bool:
        """
        Returns True if every product fits individually in the sorted box dimensions.
        """
        sorted_box_dims = sorted([box.internal_length, box.internal_width, box.internal_height])
        
        for p_dims in normalized_products:
            if (p_dims[0] > sorted_box_dims[0] or 
                p_dims[1] > sorted_box_dims[1] or 
                p_dims[2] > sorted_box_dims[2]):
                return False
        return True

    @staticmethod
    def _select_best_candidate(candidates: List[Box]) -> Optional[Box]:
        """
        Selects the best box from candidates, breaking ties using smallest volume.
        """
        if not candidates:
            return None
            
        candidates.sort(key=lambda b: (b.cost, b.volume))
        return candidates[0]

