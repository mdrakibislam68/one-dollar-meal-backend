from django.core.management.base import BaseCommand
from locations.models import Country, City, StateOrDivision
import requests
import json


class Command(BaseCommand):
    def handle(self, *args, **options):  # sourcery skip: low-code-quality
        countries = requests.get(
            'https://raw.githubusercontent.com/dr5hn/countries-states-cities-database/master/countries.json')
        countries_dict = json.loads(countries.text)
        for country in countries_dict:
            try:
                Country.objects.get(
                    name=country['name'],
                    code=country['iso2'],
                    iso3=country['iso3'],
                )
                self.stdout.write(f"✔ {country['name']}")
            except Country.DoesNotExist:
                Country.objects.create(
                    name=country['name'],
                    code=country['iso2'],
                    iso3=country['iso3'],
                    phone_code=country['phone_code'].split(' and '),
                    capital=country['capital'],
                    region=country['region'],
                    subregion=country['subregion'],
                    currency=country['currency'],
                    currency_symbol=country['currency_symbol'],
                    emoji=country['emoji'],
                    timezone_name=country['timezones'][0]['zoneName'],
                    timezone_offset=country['timezones'][0]['gmtOffset'],
                    timezone_dst_offset=country['timezones'][0]['gmtOffsetName'],
                    lng=country['longitude'],
                    lat=country['latitude'],
                )
                self.stdout.write(self.style.SUCCESS(country['name']))

        self.stdout.write(self.style.SUCCESS('=============='))
        self.stdout.write(self.style.SUCCESS('Countries Imported'))
        self.stdout.write(self.style.SUCCESS('=============='))

        states = json.loads(requests.get(
            'https://raw.githubusercontent.com/dr5hn/countries-states-cities-database/master/states.json').text)
        cities = json.loads(requests.get(
            'https://raw.githubusercontent.com/dr5hn/countries-states-cities-database/master/cities.json').text)

        for city in cities:
            if state := [d for d in states if
                         d['name'] == city['state_name'] and d['state_code'] == city['state_code']]:
                state = state[0]
                country = Country.objects.get(code=city['country_code'])
                state_query, state_created = StateOrDivision.objects.get_or_create(
                    name=state['name'].replace('District', 'Division'),
                    country=country,
                    country_code=state['country_code'],
                )

                if state_created:
                    state_query.lat = state['latitude'],
                    state_query.lng = state['longitude']
                    state_query.save()
                    self.stdout.write(self.style.SUCCESS(f"✔ State or Division: {state['name']}"))
                else:
                    self.stdout.write(f"✔ State or Division: {state['name']}")

                city_query, city_created = City.objects.get_or_create(
                    name=city['name'].replace(' Division', '').replace(' District', ''),
                    country=country,
                    state_or_division=state_query,
                )

                if city_created:
                    city_query.lat = city['latitude'],
                    city_query.lng = city['longitude']
                    city_query.save()
                    self.stdout.write(self.style.SUCCESS(f"✔ City: {city['name']}"))
                else:
                    self.stdout.write(f"✔ City: {city['name']}")
