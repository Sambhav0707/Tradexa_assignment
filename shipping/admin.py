from django.contrib import admin
from .models import Box

@admin.register(Box)
class BoxAdmin(admin.ModelAdmin):
    """
    Admin configuration for the Box model.
    Implements searching, filtering, and computed readonly metrics.
    """
    list_display = (
        "name", 
        "internal_length", 
        "internal_width", 
        "internal_height", 
        "get_volume",
        "maximum_weight_capacity", 
        "cost"
    )
    list_filter = ("cost", "maximum_weight_capacity")
    search_fields = ("name",)
    ordering = ("cost",)
    readonly_fields = ("get_volume",)

    def get_volume(self, obj) -> str:
        """
        Formats volume property output with units for the admin list view.
        """
        return f"{obj.volume:.2f} cm³"
    get_volume.short_description = "Volume"
