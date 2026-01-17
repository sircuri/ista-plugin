"""API client for Ista portal."""
import logging
from typing import Any

import aiohttp
from bs4 import BeautifulSoup

from .const import BASE_URL, DATA_URL

_LOGGER = logging.getLogger(__name__)


class IstaApiClient:
    """API client for Ista portal."""

    def __init__(self, username: str, password: str, session: aiohttp.ClientSession):
        """Initialize the API client."""
        self.username = username
        self.password = password
        self.session = session
        self._authenticated = False

    async def authenticate(self) -> bool:
        """Authenticate with the Ista portal."""
        try:
            # Step 1: Get the initial page to start the OIDC flow
            async with self.session.get(BASE_URL) as response:
                if response.status != 200:
                    _LOGGER.error("Failed to load initial page: %s", response.status)
                    return False

            # Step 2: Click the login link to get to the OIDC login page
            login_page_url = f"{BASE_URL}/home/index"
            async with self.session.get(login_page_url) as response:
                if response.status != 200:
                    _LOGGER.error("Failed to load login page: %s", response.status)
                    return False
                login_page_html = await response.text()
                login_url = str(response.url)

            # Step 3: Submit the login form
            soup = BeautifulSoup(login_page_html, "html.parser")

            # Find the form action URL (if it exists)
            form = soup.find("form")
            if form and form.get("action"):
                form_action = form.get("action")
                if not form_action.startswith("http"):
                    # Construct full URL from relative path
                    from urllib.parse import urljoin
                    form_action = urljoin(login_url, form_action)
            else:
                # Use the current URL if no form action found
                form_action = login_url

            # Prepare login data
            login_data = {
                "username": self.username,
                "password": self.password,
            }

            # Submit the login form
            async with self.session.post(
                form_action, data=login_data, allow_redirects=True
            ) as response:
                if response.status != 200:
                    _LOGGER.error("Login failed: %s", response.status)
                    return False

                # Check if we're redirected back to the main page
                final_url = str(response.url)
                if BASE_URL in final_url and "login" not in final_url.lower():
                    self._authenticated = True
                    _LOGGER.info("Successfully authenticated with Ista portal")
                    return True

                _LOGGER.error("Authentication failed - not redirected to main page")
                return False

        except Exception as err:
            _LOGGER.error("Exception during authentication: %s", err)
            return False

    async def get_consumption_data(self) -> dict[str, Any]:
        """Get consumption data from the Ista portal."""
        if not self._authenticated:
            if not await self.authenticate():
                raise Exception("Authentication failed")

        try:
            async with self.session.get(DATA_URL) as response:
                if response.status != 200:
                    # Try to re-authenticate
                    _LOGGER.warning("Failed to get data, trying to re-authenticate")
                    self._authenticated = False
                    if not await self.authenticate():
                        raise Exception("Re-authentication failed")

                    async with self.session.get(DATA_URL) as retry_response:
                        if retry_response.status != 200:
                            raise Exception(f"Failed to get data: {retry_response.status}")
                        html = await retry_response.text()
                else:
                    html = await response.text()

            # Parse the HTML to extract consumption data
            soup = BeautifulSoup(html, "html.parser")

            rooms = []
            total_consumption = 0.0
            unit = "units"

            # Find the data table (it has an ID like "datatable0")
            table = soup.find("table", id=lambda x: x and x.startswith("datatable"))

            if not table:
                _LOGGER.error("Could not find data table in HTML")
                raise Exception("Data table not found")

            # Find all rows with id starting with "detailrow_" - these are the main room rows
            # Example: <tr class="tableRowAlternator1 hand" id="detailrow_1_0_0">
            room_rows = table.find_all("tr", id=lambda x: x and x.startswith("detailrow_"))

            for row in room_rows:
                cells = row.find_all("td")
                if len(cells) >= 3:
                    room_name = cells[0].get_text(strip=True)
                    meter_number = cells[1].get_text(strip=True)
                    consumption_text = cells[2].get_text(strip=True)

                    # Parse consumption value (e.g., "108 units" or "0 units")
                    # Handle both integer and decimal values (e.g., "1.273 units")
                    import re
                    consumption_match = re.search(r"([\d.]+)\s*(\w+)?", consumption_text)
                    if consumption_match:
                        try:
                            consumption_value = float(consumption_match.group(1))
                            if consumption_match.group(2):
                                unit = consumption_match.group(2)

                            rooms.append({
                                "name": room_name,
                                "meter_number": meter_number,
                                "consumption": consumption_value,
                            })

                            _LOGGER.debug(
                                "Found room: %s (meter: %s) = %s %s",
                                room_name,
                                meter_number,
                                consumption_value,
                                unit,
                            )
                        except (ValueError, AttributeError) as e:
                            _LOGGER.warning("Failed to parse consumption for %s: %s", room_name, e)
                            continue

            # Find the total row (has class "tableTotal")
            # Example: <tr><td class="tableTotal">Total</td>...<td class="tableTotal">1.273 units</td>...
            total_row = table.find("tr", class_=lambda x: x and "tableTotal" in str(x))
            if total_row:
                total_cells = total_row.find_all("td")
                for cell in total_cells:
                    if cell.get("class") and "tableTotal" in cell.get("class"):
                        total_text = cell.get_text(strip=True)
                        # Parse total (e.g., "1.273 units")
                        import re
                        total_match = re.search(r"([\d.]+)\s*(\w+)?", total_text)
                        if total_match:
                            try:
                                total_consumption = float(total_match.group(1))
                                _LOGGER.debug("Found total consumption: %s %s", total_consumption, unit)
                                break
                            except ValueError:
                                pass

            # If we didn't find a total row, calculate it from rooms
            if total_consumption == 0 and rooms:
                total_consumption = sum(room["consumption"] for room in rooms)
                _LOGGER.debug("Calculated total consumption from rooms: %s", total_consumption)

            _LOGGER.info(
                "Successfully parsed consumption data: %d rooms, total: %s %s",
                len(rooms),
                total_consumption,
                unit,
            )

            return {
                "total_consumption": total_consumption,
                "rooms": rooms,
                "unit": unit,
            }

        except Exception as err:
            _LOGGER.error("Failed to get consumption data: %s", err)
            raise


class IstaApiError(Exception):
    """Exception for Ista API errors."""
