from nicegui import ui, run
import requests
import requests_cache
import os
from datetime import datetime

# API Configuration
WEATHER_API_KEY = os.environ.get('WEATHER_API_KEY')

session = requests_cache.CachedSession(
    'weather_cache',
    backend='memory',
    expire_after=600
)

# Theme Configuration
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


# Weather Icons
def weather_symbol(code, is_day=1):

    if code == 1000:
        return '☀️' if is_day else '🌙'

    if code == 1003:
        return '⛅'

    if code in (1006, 1009):
        return '☁️'

    if code in (1030, 1135, 1147):
        return '🌫️'

    if code in (1087, 1273, 1276, 1279, 1282):
        return '⛈️'

    if code in (
        1066, 1114, 1117, 1210,
        1213, 1216, 1219, 1222,
        1225, 1255, 1258
    ):
        return '❄️'

    return '🌧️'


# Weather Information Card
def weather_card(title, value, icon):

    with ui.card().classes(
        'flex-1 min-w-36 items-center p-5'
    ).style(
        'background: #1c142e;'
        'border: 1px solid #6941a5;'
        'border-radius: 18px;'
    ):

        ui.icon(icon).classes(
            'text-4xl text-purple-400'
        )

        ui.label(title).classes(
            'text-sm text-gray-400'
        )

        ui.label(value).classes(
            'text-2xl font-bold'
        )


# Weather API Request
def fetch_weather(city):

    response = session.get(
        'https://api.weatherapi.com/v1/forecast.json',
        params={
            'key': WEATHER_API_KEY,
            'q': city,
            'days': 3,
            'aqi': 'no',
            'alerts': 'no'
        },
        timeout=20
    )

    return response.status_code, response.json()


# Main Weather Function
async def get_weather():

    city = (city_input.value or '').strip()

    if not city:
        ui.notify(
            'Please enter a city name',
            type='warning'
        )
        return

    if not WEATHER_API_KEY:
        ui.notify(
            'Weather API key is missing',
            type='negative'
        )
        return

    search_button.disable()
    loading.set_visibility(True)

    try:

        status, data = await run.io_bound(
            fetch_weather, city
        )

        if status == 429:
            ui.notify(
                'API limit reached. Please try again later.',
                type='warning'
            )
            return

        if status != 200:
            error_message = data.get(
                'error', {}
            ).get(
                'message', 'Unable to load weather'
            )

            ui.notify(
                error_message,
                type='negative'
            )
            return

        location = data['location']
        current = data['current']
        forecast = data['forecast']['forecastday']

        condition = current['condition']['text']

        emoji = weather_symbol(
            current['condition']['code'],
            current.get('is_day', 1)
        )

        result.clear()

        with result:

            # Main Weather Card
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
                    f"{location['country']}"
                ).classes(
                    'text-2xl font-bold text-center'
                )

                ui.label(emoji).classes(
                    'text-7xl'
                )

                ui.label(
                    f"{current['temp_c']}°C"
                ).classes(
                    'text-6xl font-bold'
                )

                ui.label(condition).classes(
                    'text-xl text-purple-300'
                )

                ui.label(
                    f"Updated: {current['last_updated']}"
                ).classes(
                    'text-sm text-gray-400'
                )

            # Weather Metrics
            with ui.row().classes(
                'w-full gap-4'
            ):

                weather_card(
                    'Humidity',
                    f"{current['humidity']}%",
                    'water_drop'
                )

                weather_card(
                    'Wind Speed',
                    f"{current['wind_kph']} km/h",
                    'air'
                )

                weather_card(
                    'Feels Like',
                    f"{current['feelslike_c']}°C",
                    'thermostat'
                )

                weather_card(
                    'Visibility',
                    f"{current['vis_km']} km",
                    'visibility'
                )

                weather_card(
                    'UV Index',
                    str(current['uv']),
                    'wb_sunny'
                )

                weather_card(
                    'Pressure',
                    f"{current['pressure_mb']} hPa",
                    'speed'
                )

            # Forecast Section
            ui.label(
                f'02 / {len(forecast)}-DAY WEATHER FORECAST'
            ).classes(
                'text-xl font-bold text-purple-300 mt-5'
            )

            with ui.row().classes(
                'w-full gap-4'
            ):

                for item in forecast:

                    day = datetime.strptime(
                        item['date'],
                        '%Y-%m-%d'
                    ).strftime('%a, %d %b')

                    info = item['day']

                    symbol = weather_symbol(
                        info['condition']['code']
                    )

                    with ui.card().classes(
                        'flex-1 min-w-40 items-center p-5'
                    ).style(
                        'background: #1c142e;'
                        'border: 1px solid #6941a5;'
                        'border-radius: 16px;'
                    ):

                        ui.label(day).classes(
                            'font-bold text-purple-300'
                        )

                        ui.label(symbol).classes(
                            'text-5xl'
                        )

                        ui.label(
                            info['condition']['text']
                        ).classes(
                            'text-sm text-center'
                        )

                        ui.label(
                            f"Max: {info['maxtemp_c']}°C"
                        ).classes(
                            'text-lg font-bold'
                        )

                        ui.label(
                            f"Min: {info['mintemp_c']}°C"
                        ).classes(
                            'text-gray-400'
                        )

                        ui.label(
                            f"Rain: {info['daily_chance_of_rain']}%"
                        ).classes(
                            'text-sm text-blue-300'
                        )

        ui.notify(
            'Weather updated successfully',
            type='positive'
        )

    except requests.exceptions.Timeout:

        ui.notify(
            'Connection timed out. Please try again.',
            type='negative'
        )

    except requests.exceptions.RequestException:

        ui.notify(
            'Network error. Please try again.',
            type='negative'
        )

    except Exception:

        ui.notify(
            'Unable to load weather. Please try again.',
            type='negative'
        )

    finally:

        loading.set_visibility(False)
        search_button.enable()


# Header
with ui.header().classes(
    'items-center justify-between p-4'
).style(
    'background: #130d23;'
    'border-bottom: 1px solid #6941a5;'
):

    ui.label('SRIDHAR.WEATHER').classes(
        'text-2xl font-bold text-purple-300'
    )

    ui.label('WEATHER INTELLIGENCE').classes(
        'text-xs text-gray-400'
    )


# Main Dashboard
with ui.column().classes(
    'w-full max-w-6xl mx-auto p-6 gap-5'
):

    ui.label(
        'LIVE WEATHER DASHBOARD'
    ).classes(
        'text-3xl font-bold text-purple-200'
    )

    ui.label(
        'Real-time weather insights and forecasts'
    ).classes(
        'text-gray-400'
    )

    ui.label(
        '01 / SEARCH LOCATION'
    ).classes(
        'text-xl font-bold text-purple-300'
    )

    with ui.row().classes(
        'w-full items-center gap-3'
    ):

        city_input = ui.input(
            placeholder='Enter city name',
            value='Chennai'
        ).props(
            'outlined dark'
        ).classes(
            'flex-1'
        )

        search_button = ui.button(
            'SEARCH',
            icon='search',
            on_click=get_weather
        ).classes(
            'h-14 px-5'
        )

        city_input.on(
            'keydown.enter',
            get_weather
        )

    loading = ui.spinner(
        size='lg',
        color='purple'
    )

    loading.set_visibility(False)

    result = ui.column().classes(
        'w-full gap-5'
    )

    ui.separator().classes('mt-6')

    with ui.column().classes(
        'w-full items-center gap-2'
    ):

        ui.label(
            'Designed & Developed by SRIDHAR'
        ).classes(
            'text-sm text-purple-200 font-bold'
        )

        ui.link(
            'Weather data provided by WeatherAPI',
            'https://www.weatherapi.com/'
        ).classes(
            'text-sm text-gray-400'
        )

        ui.label(
            'Python • NiceGUI • REST API'
        ).classes(
            'text-xs text-gray-500'
        )


# Run Application
ui.run(
    host='0.0.0.0',
    port=int(os.environ.get('PORT', 8080)),
    reload=False,
    show=False,
    title='SRIDHAR | Weather App'
)