import csv
from django.core.management.base import BaseCommand
from routing.models import FuelStation

class Command(BaseCommand):

    def add_arguments(self, parser):
        parser.add_argument('csv_file', type=str, help='Path to the fuel prices CSV file')

    def handle(self, *args, **options):
        # Clear out any partial data from the aborted run
        FuelStation.objects.all().delete()
        
        stations_to_create = []

        with open(options['csv_file'], mode='r', encoding='utf-8-sig') as file:
            reader = csv.DictReader(file)
            
            for row in reader:
                station = FuelStation(
                    opis_id=int(row['OPIS Truckstop ID']),
                    name=row['Truckstop Name'],
                    address=row['Address'],
                    city=row['City'].strip(),
                    state=row['State'].strip(),
                    rack_id=int(row['Rack ID']),
                    retail_price=float(row['Retail Price'])
                )
                stations_to_create.append(station)

        FuelStation.objects.bulk_create(stations_to_create)
        self.stdout.write(self.style.SUCCESS(f"Successfully imported {len(stations_to_create)} stations in seconds!"))