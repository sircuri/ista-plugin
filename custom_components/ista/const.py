"""Constants for the Ista integration."""

DOMAIN = "ista"

# Configuration
CONF_USERNAME = "username"
CONF_PASSWORD = "password"

# URLs
BASE_URL = "https://mijn.ista.nl"
LOGIN_URL = "https://login.ista.com/realms/portal_nl/protocol/openid-connect/auth"
DATA_URL = f"{BASE_URL}/Home/Data"

# Update interval (in seconds)
UPDATE_INTERVAL = 3600  # 1 hour

# Sensor types
SENSOR_TYPE_TOTAL = "total"
SENSOR_TYPE_ROOM = "room"
