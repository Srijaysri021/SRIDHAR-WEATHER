from nicegui import ui
import requests
import os
from datetime import datetime
import requests_cache

requests_cache.install_cache('weather_cache', backend='memory', expire_after=600)

ui.dark_mode().enable()

ui.colors(
    primary='#8b5cf6',
    secondary='#c4b5fd',
    accent='#a855f7'
)

ui.query('body').style(
    'background-color: #090611; color: white;'
)

ui.page_title('SRIDHAR | Weather App')

WEATHER_CODES = {
    0: ('Clear Sky', '☀️'),
    1: ('Mainly Clear', '🌤️'),
    2: ('Partly Cloudy', '⛅'),
    3: ('Overcast', '☁️'),
    45: ('Fog', '🌫️'),
    48: ('Fog', '🌫️'),
    51: ('Light Drizzle', '🌦️'),
    53: ('Drizzle', '🌦️'),
    55: ('Heavy Drizzle', '🌧️'),
    61: ('Light Rain', '🌧️'),
    63: ('Rain', '🌧️'),
    65: ('Heavy Rain', '🌧️'),
    71: ('Light Snow', '❄️'),
    73: ('Snow', '❄️'),
    75: ('Heavy Snow', '❄️'),
    80: ('Rain Showers', '🌦️'),
    81: ('Rain Showers', '🌧️'),
    82: ('Heavy Showers', '🌧️'),
    95: ('Thunderstorm', '⛈️'),
    96: ('Thunderstorm', '⛈️'),
    99: ('Thunderstorm', '⛈️')
}


def weather_info(code):
    return WEATHER_CODES.get(
        code, ('Other Conditions', '🌡️')
    )


def weather_card(title, value, icon):
    with ui.card().classes(
        'flex-1 min-w-36 items-center p-5'
    ).style(
        'background: #1c142e;'
        'border: 1px solid #6941a5;'
        'border-radius: 16px;'
    ):
        ui.icon(icon).classes(
            'text-3xl text-purple-300'
        )
        ui.label(title).classes('text-gray-400')
        ui.label(value).classes(
            'text-xl font-bold'
        )


def get_weather():
    city = city_input.value.strip()

    if not city:
        ui.notify(
            'Please enter a city name',
            type='warning'
        )
        return

    result.clear()

    try:
        geo = requests.get(
            'https://geocoding-api.open-meteo.com/v1/search',
            params={
                'name': city,
                'count': 1,
                'language': 'en',
                'format': 'json'
            },
            timeout=15
        )

        geo.raise_for_status()
        locations = geo.json().get('results', [])

        if not locations:
            ui.notify(
                'City not found',
                type='negative'
            )
            return

        location = locations[0]

        response = requests.get(
            'https://api.open-meteo.com/v1/forecast',
            params={
                'latitude': location['latitude'],
                'longitude': location['longitude'],
                'current': (
                    'temperature_2m,'
                    'relative_humidity_2m,'
                    'apparent_temperature,'
                    'weather_code,'
                    'wind_speed_10m'
                ),
                'daily': (
                    'weather_code,'
                    'temperature_2m_max,'
                    'temperature_2m_min'
                ),
                'timezone': 'auto',
                'forecast_days': 7
            },
            timeout=15
        )

        response.raise_for_status()
        data = response.json()

        current = data['current']
        daily = data['daily']

        condition, emoji = weather_info(
            current['weather_code']
        )

        with result:

            with ui.card().classes(
                'w-full items-center p-8'
            ).style(
                'background: linear-gradient('
                '135deg, #130d23, #30204e);'
                'border: 1px solid #8b5cf6;'
                'border-radius: 24px;'
            ):
                ui.label(
                    f"{location['name']}, "
                    f"{location.get('country', '')}"
                ).classes('text-2xl font-bold')

                ui.label(emoji).classes('text-7xl')

                ui.label(
                    f"{current['temperature_2m']}°C"
                ).classes('text-6xl font-bold')

                ui.label(condition).classes(
                    'text-xl text-purple-300'
                )

                ui.label(
                    f"Updated: {current['time'].replace('T', ' ')}"
                ).classes('text-sm text-gray-400')

            with ui.row().classes('w-full gap-4'):

                weather_card(
                    'Humidity',
                    f"{current['relative_humidity_2m']}%",
                    'water_drop'
                )

                weather_card(
                    'Wind Speed',
                    f"{current['wind_speed_10m']} km/h",
                    'air'
                )

                weather_card(
                    'Feels Like',
                    f"{current['apparent_temperature']}°C",
                    'thermostat'
                )

            ui.label(
                '02 / 7-DAY WEATHER FORECAST'
            ).classes(
                'text-xl font-bold text-purple-300 mt-5'
            )

            with ui.row().classes('w-full gap-3'):

                for i in range(len(daily['time'])):

                    day = datetime.strptime(
                        daily['time'][i],
                        '%Y-%m-%d'
                    ).strftime('%a, %d %b')

                    description, symbol = weather_info(
                        daily['weather_code'][i]
                    )

                    with ui.card().classes(
                        'flex-1 min-w-28 items-center p-4'
                    ).style(
                        'background: #1c142e;'
                        'border: 1px solid #6941a5;'
                        'border-radius: 14px;'
                    ):
                        ui.label(day).classes('font-bold')
                        ui.label(symbol).classes('text-4xl')

                        ui.label(description).classes(
                            'text-xs text-center'
                        )

                        ui.label(
                            f"{daily['temperature_2m_max'][i]}°C"
                        ).classes('font-bold')

                        ui.label(
                            f"{daily['temperature_2m_min'][i]}°C"
                        ).classes('text-gray-400')

        ui.notify(
            'Weather updated successfully',
            type='positive'
        )

    except Exception as error:
        ui.notify(
            f'Unable to load weather: {error}',
            type='negative'
        )


with ui.header().classes(
    'items-center justify-between p-4'
).style(
    'background: #130d23;'
    'border-bottom: 1px solid #6941a5;'
):
    ui.label('SRIDHAR.WEATHER').classes(
        'text-2xl font-bold text-purple-300'
    )

    ui.icon('cloud').classes(
        'text-3xl text-purple-300'
    )


with ui.column().classes(
    'w-full max-w-5xl mx-auto p-5 gap-5'
):

    ui.label('LIVE WEATHER DASHBOARD').classes(
        'text-3xl font-bold text-purple-300'
    )

    ui.label(
        'Real-time weather insights and forecasts'
    ).classes('text-gray-400')

    ui.label('01 / SEARCH LOCATION').classes(
        'text-xl font-bold text-purple-300'
    )

    with ui.row().classes('w-full items-center'):

        city_input = ui.input(
            placeholder='Enter city name',
            value='Chennai'
        ).props('outlined dark').classes('flex-1')

        city_input.on('keydown.enter', get_weather)

        ui.button(
            'SEARCH',
            icon='search',
            on_click=get_weather
        ).classes('p-3')

    result = ui.column().classes('w-full gap-5')

    ui.label(
        'Designed & Developed by SRIDHAR'
    ).classes(
        'w-full text-center text-purple-300 mt-5'
    )

    ui.link(
        'Weather data provided by Open-Meteo',
        'https://open-meteo.com/'
    ).classes('w-full text-center text-gray-400')


ui.timer(0.5, get_weather, once=True)

ui.run(
    host='0.0.0.0',
    port=int(os.environ.get('PORT', 8085)),
    reload=False,
    title='SRIDHAR WEATHER'
)