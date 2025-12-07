import os
import json
import requests
import folium
from geopy.distance import lonlat, distance
from pprint import pprint
from dotenv import load_dotenv


def fetch_coordinates(apikey, address):
    base_url = "https://geocode-maps.yandex.ru/1.x"
    response = requests.get(base_url, params={
        "geocode": address,
        "apikey": apikey,
        "format": "json",
    })
    response.raise_for_status()
    found_places = response.json()['response']['GeoObjectCollection']['featureMember']

    if not found_places:
        return None

    most_relevant = found_places[0]
    lon, lat = most_relevant['GeoObject']['Point']['pos'].split(" ")
    return lon, lat

def min_distance_to_shop(coffeshop):
    return coffeshop['distance']

def main():
    with open("coffee.json", "r", encoding="CP1251") as coffee_shops:
        file_contents = coffee_shops.read()
    coffee_shops_base = json.loads(file_contents)
    
    load_dotenv()
    apikey = os.getenv('APIKEY_MAP')
    your_place = input("Где вы находитесь? ")
    me_coords = fetch_coordinates(apikey, your_place)
    
    coffee_shops_with_distance = []  
    for coffee_shop in coffee_shops_base:
        new_coffee_shop = dict()
        shop_coords = tuple(coffee_shop['geoData']['coordinates'])
        distance_to_shop = distance(lonlat(*me_coords), lonlat(*shop_coords)).km
        new_coffee_shop['title'] = coffee_shop['Name']
        new_coffee_shop['distance'] = distance_to_shop
        new_coffee_shop['latitude'] = coffee_shop['geoData']['coordinates'][1]
        new_coffee_shop['longitude'] = coffee_shop['geoData']['coordinates'][0]
        coffee_shops_with_distance.append(new_coffee_shop)
    coffee_nearby = sorted(coffee_shops_with_distance, key=min_distance_to_shop)[0:5]
    
    folium_coords = [float(me_coords[1]), float(me_coords[0])]
    m = folium.Map(folium_coords, zoom_start=12)
    for shop in coffee_nearby:
        folium.Marker(
            location=[shop['latitude'], shop['longitude']],
            tooltip="Click!",
            popup=shop['title'],
            icon=folium.Icon(icon="cloud"),
        ).add_to(m)
        m.save('index.html')

if __name__ == '__main__':
    main()