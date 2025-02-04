from django.shortcuts import render, redirect
from .models import Plan, Coordinate
from django.db import IntegrityError
from django.contrib.auth.decorators import login_required
import json
import pyproj
from .models import Plan, Coordinate, UserMap
import folium
from django.contrib.staticfiles.storage import staticfiles_storage
from django.contrib import messages
from django.shortcuts import render, get_object_or_404
from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator, RegexValidator
from pyproj import Transformer
from django.contrib.admin.views.decorators import staff_member_required
from geopy.geocoders import Nominatim
from leaflet.forms.widgets import LeafletWidget
import csv
from django.http import HttpResponse
from geopy.geocoders import Nominatim  # Geocoding library
from .forms import UserUpdateForm, ProfileUpdateForm  # Import your forms
from django.db.models import Q
from .forms import SearchForm
from .models import Profile
from geopy.geocoders import Photon
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.db import IntegrityError
from django.shortcuts import redirect, render
from .models import Plan, Coordinate
from django.shortcuts import render, redirect
from django.contrib import messages
from geopy.geocoders import Photon
from geopy.exc import GeocoderTimedOut, GeocoderServiceError
from .forms import UserUpdateForm, ProfileUpdateForm


@login_required
def add_plan(request):
    if request.method == 'POST':
        try:
            plannumber = request.POST.get('plannumber')
            area = request.POST.get('area')
            location = request.POST.get('location')
            surveyor = request.POST.get('surveyor')
            coordinatesystem = request.POST.get('coordinatesystem')
            date = request.POST.get('date')
            num_coordinates = int(request.POST.get('num_coordinates'))
            plan = Plan(plannumber=plannumber, area=area, location=location,
                        surveyor=surveyor, coordinatesystem=coordinatesystem, date=date)
            plan.save()
            user = request.user
            coordinates_data = []  
            for i in range(num_coordinates):
                pillarnumber = request.POST.getlist('pillarnumber[]')[i]
                eastings = float(request.POST.getlist('eastings[]')[i])  # Convert to float
                northings = float(request.POST.getlist('northings[]')[i])  
                utm_zone_number = 32  
                p = pyproj.Proj(proj='utm', zone=utm_zone_number, ellps='clrk80', datum='NAD83')
                lon, lat = p(eastings, northings, inverse=True)
                coord = Coordinate(plan=plan, user=user, pillarnumber=pillarnumber, eastings=eastings, northings=northings,
                                   latitude=lat, longitude=lon)
                coord.save()
                coordinates_data.append({'pillarnumber': pillarnumber, 'lat': lat, 'lon': lon})
            return redirect('display_map', plannumber=plannumber) 
        except (IntegrityError, ValueError) as e:
            error_message = str(e)
            return render(request, 'add_plan.html', {'error_message': error_message})
    return render(request, 'add_plan.html')


# views.py
@login_required
def query_plan(request):
    if request.method == 'POST':
        # Get pillarnumber from the form
        pillarnumber = request.POST.get('pillarnumber')

        # Query the database
        coords = Coordinate.objects.filter(pillarnumber=pillarnumber)

        if coords.exists():
            # Get the plan associated with the coordinates
            plan = coords.first().plan

            return render(request, 'query_result.html', {'plan': plan, 'coords': coords})
        else:
            # If no coordinates are found, add a message to the user
            messages.error(request, 'There is no pillar with that number.')
            return render(request, 'query_plan.html', {'message': 'No records found.'})

    return render(request, 'query_plan.html')

def query_plan(request):
    if request.method == 'POST':
        pillarnumber = request.POST.get('pillarnumber')
        coords = Coordinate.objects.filter(pillarnumber=pillarnumber)

        if coords.exists():
            plan = coords.first().plan
            return render(request, 'query_result.html', {'plan': plan, 'coords': coords, 'pillarnumber': pillarnumber})
        else:
            messages.error(request, 'There is no pillar with that number.')
            return render(request, 'query_plan.html', {'message': 'No records found.'})

    return render(request, 'query_plan.html')

def query_result(request):
    pillarnumber = request.GET.get('pillarnumber')
    coordinates = Coordinate.objects.filter(pillarnumber=pillarnumber)
    context = {'coordinates': coordinates}
    return render(request, 'query_result.html', context)


def home(request):
    return render(request, 'home.html')

def display_map(request, plannumber):
    try:
        plan = Plan.objects.get(plannumber=plannumber)
        coordinates = Coordinate.objects.filter(plan=plan)

        # Extract latitude and longitude coordinates from the Coordinate objects
        coordinates_data = [{'lat': coord.latitude, 'lon': coord.longitude} for coord in coordinates]
        
        # Calculate the center of the map based on the first coordinate
        if coordinates_data:
            center_lat = coordinates_data[0]['lat']
            center_lon = coordinates_data[0]['lon']
        else:
            # Default center if no coordinates are available
            center_lat = 0
            center_lon = 0

        return render(request, 'display_map.html', {
            'plannumber': plannumber,
            'coordinates_data': coordinates_data,
            'center_lat': center_lat,
            'center_lon': center_lon,
        })
    except Plan.DoesNotExist:
        # Handle the case where the specified plan does not exist
        return render(request, 'display_map.html', {
            'error_message': f"Plan with plannumber '{plannumber}' does not exist."
        })


def download_csv(request):
    pillarnumber = request.GET.get('pillarnumber')
    coords = Coordinate.objects.filter(pillarnumber=pillarnumber)
    
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = f'attachment; filename="query_results.csv"'
    
    writer = csv.writer(response)
    writer.writerow(['Pillar number', 'Eastings', 'Northings'])
    
    if coords.exists():
        for coord in coords:
            writer.writerow([coord.pillarnumber, coord.eastings, coord.northings])
    else:
        writer.writerow(['No coordinates found for the given pillarnumber.'])
    
    return response


@login_required
def update_profile(request):
    if request.method == 'POST':
        user_form = UserUpdateForm(request.POST, instance=request.user)
        profile_form = ProfileUpdateForm(request.POST, request.FILES, instance=request.user.profile)
        
        if user_form.is_valid() and profile_form.is_valid():
            user_form.save()
            profile = profile_form.save(commit=False)
            profile.user = request.user
            
            # Geocoding with error handling
            geolocator = Photon(user_agent="myGeocoder", timeout=5)  # Set timeout to 5 seconds
            try:
                location = geolocator.geocode(profile.address)
                if location:
                    profile.latitude = location.latitude
                    profile.longitude = location.longitude
                else:
                    messages.warning(request, 'Address not found. Coordinates not updated.')
            except (GeocoderTimedOut, GeocoderServiceError) as e:
                messages.warning(request, f'Geocoding service error: {e}. Address not updated.')

            profile.save()
            messages.success(request, 'Your profile has been updated!')
            return redirect('profile')
    else:
        user_form = UserUpdateForm(instance=request.user)
        profile_form = ProfileUpdateForm(instance=request.user.profile)
    
    context = {
        'user_form': user_form,
        'profile_form': profile_form
    }
    return render(request, 'update_profile.html', context)

@login_required
def profile(request):
  profile = request.user.profile

  context = {
    'profile': profile
  }

  return render(request, 'profile.html', context)

@login_required
def profile(request):
  profile = request.user.profile

  context = {
    'profile': profile
  }

  return render(request, 'profile.html', context)

from django.shortcuts import render
from .forms import YourForm
import pyproj

from django.shortcuts import render
from .forms import YourForm
import pyproj

def dm_to_dd(deg, min):
    """Convert degrees and decimal minutes to decimal degrees."""
    return deg + min / 60

def dd_to_dm(dd):
    """Convert decimal degrees to degrees and decimal minutes."""
    deg = int(dd)
    min = (dd - deg) * 60
    return deg, min

from django.shortcuts import render
from pyproj import Proj
from .forms import YourForm  # Import the form class

def convert_coordinates(request):
    context = {}
    form = YourForm()

    if request.method == 'POST':
        form = YourForm(request.POST)
        if form.is_valid():
            conversion_type = form.cleaned_data['conversion_type']

            try:
                if conversion_type == 'geographic_to_utm':
                    # Retrieve form data
                    lat_deg = form.cleaned_data['lat_deg']
                    lat_min = form.cleaned_data['lat_min']
                    lon_deg = form.cleaned_data['lon_deg']
                    lon_min = form.cleaned_data['lon_min']
                    hemisphere = form.cleaned_data['hemisphere']

                    if None in (lat_deg, lat_min, lon_deg, lon_min):
                        raise ValueError("Latitude and Longitude values are required for Geographic to UTM conversion.")

                    # Convert Degrees and Minutes to Decimal Degrees
                    lat = dm_to_dd(lat_deg, lat_min)
                    lon = dm_to_dd(lon_deg, lon_min)

                    # Adjust latitude for Southern Hemisphere
                    if hemisphere == 'S':
                        lat = -lat

                    # Calculate UTM zone
                    utm_zone = int((lon + 180) // 6) + 1
                    if not (1 <= utm_zone <= 60):
                        raise ValueError(f"Invalid UTM zone calculated: {utm_zone}")

                    # Convert to UTM
                    utm = Proj(proj='utm', zone=utm_zone, ellps='WGS84')
                    utm_x, utm_y = utm(lon, lat)

                    context = {
                        'conversion_type': conversion_type,
                        'lat_deg': lat_deg,
                        'lat_min': lat_min,
                        'lon_deg': lon_deg,
                        'lon_min': lon_min,
                        'hemisphere': hemisphere,
                        'utm_zone': utm_zone,
                        'utm_x': utm_x,
                        'utm_y': utm_y,
                        'form': form
                    }

                elif conversion_type == 'utm_to_geographic':
                    # Retrieve form data
                    utm_x = form.cleaned_data['utm_x']
                    utm_y = form.cleaned_data['utm_y']
                    utm_zone = form.cleaned_data['utm_zone']
                    hemisphere = form.cleaned_data['hemisphere']

                    if None in (utm_x, utm_y, utm_zone):
                        raise ValueError("UTM X, UTM Y, and UTM zone values are required for UTM to Geographic conversion.")

                    # Convert to Geographic Coordinates
                    utm = Proj(proj='utm', zone=utm_zone, ellps='WGS84')
                    lon, lat = utm(utm_x, utm_y, inverse=True)

                    # Adjust latitude for Southern Hemisphere
                    if hemisphere == 'S':
                        lat = -lat

                    # Convert Decimal Degrees to Degrees and Minutes
                    lat_deg, lat_min = dd_to_dm(abs(lat))
                    lon_deg, lon_min = dd_to_dm(abs(lon))

                    context = {
                        'conversion_type': conversion_type,
                        'utm_x': utm_x,
                        'utm_y': utm_y,
                        'utm_zone': utm_zone,
                        'hemisphere': hemisphere,
                        'lat_deg': lat_deg,
                        'lat_min': lat_min,
                        'lon_deg': lon_deg,
                        'lon_min': lon_min,
                        'latitude': lat,
                        'longitude': lon,
                        'form': form
                    }

            except Exception as e:
                form.add_error(None, f"Error during conversion: {str(e)}")

    context['form'] = form
    return render(request, 'convert_coordinates.html', context)



@login_required
def search_surveyors(request):
    if request.method == 'POST':
        form = SearchForm(request.POST)
        if form.is_valid():
            search_query = form.cleaned_data['search_query']
            search_results = Profile.objects.filter(
                Q(user__username__icontains=search_query) |
                Q(address__icontains=search_query)
            )
            return render(request, 'search_results.html', {'search_results': search_results})
    else:
        form = SearchForm()
    return render(request, 'search.html', {'form': form})

def view_map(request):
    user_profile = request.user.profile
    user_lat = user_profile.latitude
    user_lon = user_profile.longitude
    user_address = user_profile.address
    
    return render(request, 'view_map.html', {
        'user_lat': user_lat,
        'user_lon': user_lon,
        'user_address': user_address,
        'leaflet_widget': LeafletWidget(),
    })

def contact_us(request):
    return render(request, 'contact_us.html')


from django.shortcuts import render
from .models import Parcel
from django.contrib.gis.geos import Point

def check_coordinates(request):
    result = None
    if request.method == 'POST':
        try:
            x1 = float(request.POST.get('x1'))
            y1 = float(request.POST.get('y1'))
            x2 = float(request.POST.get('x2'))
            y2 = float(request.POST.get('y2'))
            x3 = float(request.POST.get('x3'))
            y3 = float(request.POST.get('y3'))
        except (TypeError, ValueError):
            return render(request, 'check_coordinates.html', {'result': 'Invalid coordinates'})

        # Create Point objects using UTM coordinates
        point1 = Point(x1, y1, srid=32632)  # Ensure the SRID matches the UTM zone
        point2 = Point(x2, y2, srid=32632)
        point3 = Point(x3, y3, srid=32632)

        result = 'Free from government ownership'

        for parcel in Parcel.objects.all():
            # Ensure parcel polygons are treated as UTM (srid=32632)
            parcel_polygon = parcel.polygon
            parcel_polygon.srid = 32632

            if parcel_polygon.contains(point1) or parcel_polygon.contains(point2) or parcel_polygon.contains(point3):
                result = 'Government owned'
                break

    return render(request, 'check_coordinates.html', {'result': result})


