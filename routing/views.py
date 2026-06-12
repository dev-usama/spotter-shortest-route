from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from routing.optimizer import get_route_and_metadata, optimize_fuel_route

class FuelRouteCalculatorView(APIView):
    """
    API Endpoint to calculate the optimal route map and fuel stops
    based on cost-effective pricing across states.
    """
    def get(self, request, *args, **kwargs):
        start = request.query_params.get('start')
        finish = request.query_params.get('finish')

        if not start or not finish:
            return Response(
                {"error": "Please provide both 'start' and 'finish' locations as query parameters."},
                status=status.HTTP_400_BAD_REQUEST
            )

        # 1. Fetch route coordinates and metadata in one single external API call
        route_metadata = get_route_and_metadata(start, finish)
        
        if not route_metadata:
            return Response(
                {"error": "Could not generate a route between the provided locations. Please verify the addresses."},
                status=status.HTTP_422_UNPROCESSABLE_ENTITY
            )

        # 2. Run our local calculation engine to determine optimal stops and costs
        fuel_stops, total_money_spent = optimize_fuel_route(route_metadata)

        # 3. Formulate the response payload mapping directly to your specifications
        response_data = {
            "total_distance_miles": round(route_metadata["total_distance"], 2),
            "total_money_spent": total_money_spent,
            "fuel_stops_required": fuel_stops,
            "map_route_coordinates": route_metadata["route_points"] # Full map route polyline array
        }

        return Response(response_data, status=status.HTTP_200_OK)