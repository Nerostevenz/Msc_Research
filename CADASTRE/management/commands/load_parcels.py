# myapp/management/commands/load_parcels.py
from django.contrib.gis.geos import Polygon, MultiPolygon
import json
from django.core.management.base import BaseCommand
from django.contrib.gis.geos import Polygon
from CADASTRE.models import Parcel

class Command(BaseCommand):
    help = 'Load parcels from GeoJSON file'

    def add_arguments(self, parser):
        parser.add_argument('geojson_file', type=str, help='restricted.json')

    def handle(self, *args, **kwargs):
        geojson_file = kwargs['geojson_file']
        with open(geojson_file, 'r') as file:
            data = json.load(file)

            unsupported_count = 0

            for feature in data['features']:
                geom = feature['geometry']
                if 'rings' in geom:
                    # Process Polygon
                    polygon = Polygon(geom['rings'][0])
                else:
                    unsupported_count += 1
                    self.stdout.write(self.style.ERROR(f'Unsupported geometry structure: {geom}'))
                    continue

                # Handle the properties and create Parcel
                properties = feature.get('attributes', {})
                name = properties.get('OBJECTID', 'Unknown')

                Parcel.objects.create(name=name, polygon=polygon)

            self.stdout.write(self.style.SUCCESS(f'Successfully loaded parcels with {unsupported_count} unsupported geometries'))



