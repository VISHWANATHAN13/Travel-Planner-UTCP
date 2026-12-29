def get_travel_tools_manual() -> dict:
    return {
        "manual_version": "1.0.0",
        "utcp_version": "1.0.2",
        "tools": [
            {
                "name": "geocode_city",
                "description": "Find coordinates and location details for a city.",
                "tags": ["travel", "location", "geocoding"],
                "inputs": {
                    "type": "object",
                    "properties": {
                        "name": {"type": "string"},
                        "count": {"type": "integer"},
                        "language": {"type": "string"},
                        "format": {"type": "string"},
                    },
                    "required": ["name"],
                },
                "outputs": {"type": "object"},
                "tool_call_template": {
                    "call_template_type": "http",
                    "url": "https://geocoding-api.open-meteo.com/v1/search",
                    "http_method": "GET",
                },
            },
            {
                "name": "get_current_weather",
                "description": "Get current weather for geographic coordinates.",
                "tags": ["travel", "weather"],
                "inputs": {
                    "type": "object",
                    "properties": {
                        "latitude": {"type": "number"},
                        "longitude": {"type": "number"},
                        "current": {"type": "string"},
                        "timezone": {"type": "string"},
                    },
                    "required": ["latitude", "longitude", "current"],
                },
                "outputs": {"type": "object"},
                "tool_call_template": {
                    "call_template_type": "http",
                    "url": "https://api.open-meteo.com/v1/forecast",
                    "http_method": "GET",
                },
            },
            {
                "name": "get_daily_forecast",
                "description": (
                    "Get a daily weather forecast for coordinates "
                    "and a specified date range."
                ),
                "tags": ["travel", "weather", "forecast"],
                "inputs": {
                    "type": "object",
                    "properties": {
                        "latitude": {"type": "number"},
                        "longitude": {"type": "number"},
                        "start_date": {"type": "string"},
                        "end_date": {"type": "string"},
                        "daily": {"type": "string"},
                        "timezone": {"type": "string"},
                    },
                    "required": [
                        "latitude",
                        "longitude",
                        "start_date",
                        "end_date",
                        "daily",
                    ],
                },
                "outputs": {"type": "object"},
                "tool_call_template": {
                    "call_template_type": "http",
                    "url": "https://api.open-meteo.com/v1/forecast",
                    "http_method": "GET",
                },
            },
            {
                "name": "search_nearby_places",
                "description": (
                    "Search OpenStreetMap for tourism and outdoor "
                    "places around geographic coordinates."
                ),
                "tags": [
                    "travel",
                    "places",
                    "attractions",
                    "openstreetmap",
                ],
                "inputs": {
                    "type": "object",
                    "properties": {
                        "data": {"type": "string"},
                    },
                    "required": ["data"],
                },
                "outputs": {"type": "object"},
                "tool_call_template": {
                    "call_template_type": "http",
                        "url": "https://ovp.dresel.systems/api-as/interpreter",
                    "http_method": "GET",
                    "headers": {
                        "User-Agent": "TravelPlannerUTCP-Learning/0.1",
                    },
                },
            },
            {
            "name": "get_driving_matrix",
            "description": (
                "Calculate driving distances and durations "
                "between multiple coordinates."
            ),
            "tags": [
                "travel",
                "routing",
                "distance",
                "osrm",
            ],
            "inputs": {
                "type": "object",
                "properties": {
                    "coordinates": {"type": "string"},
                    "annotations": {"type": "string"},
                },
                "required": [
                    "coordinates",
                    "annotations",
                ],
            },
            "outputs": {"type": "object"},
            "tool_call_template": {
                "call_template_type": "http",
                "url": (
                    "https://router.project-osrm.org/"
                    "table/v1/driving/{coordinates}"
                ),
                "http_method": "GET",
            },
        },
                {
            "name": "get_india_holidays",
            "description": (
                "Get Indian government, bank or market holidays "
                "for a year and optional state."
            ),
            "tags": [
                "travel",
                "holidays",
                "india",
                "calendar",
            ],
            "inputs": {
                "type": "object",
                "properties": {
                    "year": {
                        "type": "integer",
                    },
                    "type": {
                        "type": "string",
                    },
                    "state": {
                        "type": "string",
                    },
                },
                "required": [
                    "year",
                    "type",
                ],
            },
            "outputs": {
                "type": "object",
            },
            "tool_call_template": {
                "call_template_type": "http",
                "url": (
                    "https://api.dharun.dev/"
                    "v1/holidays/{year}"
                ),
                "http_method": "GET",
                "headers": {
                    "User-Agent": (
                        "TravelPlannerUTCP-Learning/0.1"
                    ),
                },
            },
        },
        {
            "name": "get_exchange_rate",
            "description": (
                "Get the latest reference exchange rate for "
                "one currency pair."
            ),
            "tags": [
                "travel",
                "currency",
                "exchange-rate",
            ],
            "inputs": {
                "type": "object",
                "properties": {
                    "base": {
                        "type": "string",
                    },
                    "quote": {
                        "type": "string",
                    },
                },
                "required": [
                    "base",
                    "quote",
                ],
            },
            "outputs": {
                "type": "object",
            },
            "tool_call_template": {
                "call_template_type": "http",
                "url": (
                    "https://api.frankfurter.dev/"
                    "v2/rate/{base}/{quote}"
                ),
                "http_method": "GET",
            },
        },
        ],
    }
