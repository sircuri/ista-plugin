# Testing Notes for Ista Integration

## ✅ HTML Parsing UPDATED - Based on Real Data

The integration has been **updated with actual HTML structure** from the Ista portal (mijn.ista.nl). The parsing logic in `api.py` now correctly extracts:
- Room names (e.g., "Bedroom", "Kitchen", "Living room")
- Meter numbers (e.g., "203713844")
- Consumption values (e.g., "108 units", "1.273 units")
- Total consumption from the summary row

## What Needs to Be Tested

### 1. Authentication Flow

The authentication flow needs to be tested with real credentials:

```python
# In custom_components/ista/api.py, line ~20-70
async def authenticate(self) -> bool:
```

**What to verify:**
- Does the login process complete successfully?
- Are session cookies maintained?
- Is the redirect back to the main page working?

**Potential issues:**
- CSRF tokens may be required in the form
- Additional form fields may be needed
- The form action URL might be different

### 2. Data Page HTML Structure

The data parsing logic needs to be adjusted based on the **actual HTML structure** of the data page at `https://mijn.ista.nl/Home/Data`.

**Current parsing logic** (in `api.py`, line ~75-150):
- Looks for `<table>` elements
- Extracts room names, meter numbers, and consumption from table cells
- Falls back to searching `<div>` and `<span>` elements

**What you need to do:**

1. **Inspect the actual data page:**
   - Log into mijn.ista.nl
   - Navigate to /Home/Data
   - Open browser DevTools (F12)
   - Inspect the HTML structure

2. **Identify the data elements:**
   - How are rooms listed? (table, divs, list, etc.)
   - Where is the room name? (class, id, data attributes)
   - Where is the meter number?
   - Where is the consumption value?
   - What unit is displayed? (units, kWh, m³, etc.)

3. **Update the parsing logic in `api.py`:**

```python
# Example: If data is in a table with specific classes
tables = soup.find_all("table", class_="consumption-table")

# Example: If data is in divs with specific structure
rooms_divs = soup.find_all("div", class_="room-consumption")
for div in rooms_divs:
    room_name = div.find("span", class_="room-name").text
    consumption = div.find("span", class_="consumption-value").text
    # ... parse and extract
```

### 3. Testing Checklist

- [ ] Authentication works with real credentials
- [ ] Session is maintained after login
- [ ] Data page loads successfully
- [ ] Room names are extracted correctly
- [ ] Meter numbers are extracted correctly
- [ ] Consumption values are extracted correctly
- [ ] Unit of measurement is identified
- [ ] Total consumption is calculated correctly
- [ ] Sensors are created in Home Assistant
- [ ] Sensor values update correctly
- [ ] Re-authentication works when session expires

## Debugging Tips

### Enable Debug Logging

Add to `configuration.yaml`:

```yaml
logger:
  default: info
  logs:
    custom_components.ista: debug
```

### Save HTML for Analysis

Add this to `api.py` to save the HTML for inspection:

```python
# In get_consumption_data method, after getting the HTML
with open("/config/ista_debug.html", "w") as f:
    f.write(html)
```

Then you can analyze the structure and adjust the parsing logic.

### Test Authentication Separately

Create a test script to verify authentication:

```python
import aiohttp
import asyncio
from custom_components.ista.api import IstaApiClient

async def test_auth():
    async with aiohttp.ClientSession() as session:
        client = IstaApiClient("your@email.com", "password", session)
        result = await client.authenticate()
        print(f"Authentication: {'Success' if result else 'Failed'}")

asyncio.run(test_auth())
```

### Test Data Retrieval

Once authentication works, test data retrieval:

```python
async def test_data():
    async with aiohttp.ClientSession() as session:
        client = IstaApiClient("your@email.com", "password", session)
        await client.authenticate()
        data = await client.get_consumption_data()
        print(f"Total: {data['total_consumption']}")
        print(f"Rooms: {data['rooms']}")

asyncio.run(test_data())
```

## Common Issues and Solutions

### Issue: No rooms found

**Possible causes:**
- HTML structure is different than expected
- Data is loaded dynamically via JavaScript
- Table/div classes have changed

**Solution:**
- Save the HTML and inspect it
- Look for the actual element structure
- Update the parsing selectors in `api.py`

### Issue: Authentication fails

**Possible causes:**
- CSRF token required
- Additional form fields needed
- Captcha or bot detection

**Solution:**
- Inspect the login form for hidden fields
- Add any required fields to `login_data` dict
- Check if cookies need to be set before form submission

### Issue: Session expires quickly

**Possible causes:**
- Session timeout on server
- Missing session cookies

**Solution:**
- Implement automatic re-authentication in `get_consumption_data`
- Store and reuse session cookies properly

## HTML Structure Examples

Once you inspect the actual page, document the structure here for reference:

### Actual Room Data Structure (Verified 2026-01-17)

```html
<table class="fullwidth" id="datatable0">
  <!-- Header row -->
  <tr>
    <td class="tableHeaderGreen">Room</td>
    <td class="tableHeaderGreen">Meter number</td>
    <td class="tableHeaderGreen">Consumption</td>
    <td class="tableHeaderGreen"></td>
  </tr>

  <!-- Room rows (id starts with "detailrow_") -->
  <tr class="tableRowAlternator1 hand" id="detailrow_1_0_0">
    <td class="width-30">Bedroom</td>
    <td class="width-30">203713844</td>
    <td class="width-30">0 units</td>
    <td class="align-right"><img id="detailbutton_1_0_0" class="width-10px hand" src="/img/media/pages/ArrowDown.png"></td>
  </tr>

  <!-- Detail rows (hidden by default, class="hiddenDetailRow") -->
  <tr id="bs_1_meter_0_1" class="hiddenDetailRow tableRowAlternator1">
    <td class="width-33"></td>
    <td class="width-30">Radiatornumber</td>
    <td class=" ">5</td>
    <td class=" "></td>
  </tr>
  <!-- ... more detail rows ... -->

  <!-- More room rows -->
  <tr class="tableRowAlternator2 hand" id="detailrow_1_1_0">
    <td class="width-30">Kitchen</td>
    <td class="width-30">203713820</td>
    <td class="width-30">108 units</td>
    <td class="align-right"><img src="/img/media/pages/ArrowDown.png"></td>
  </tr>

  <!-- Total row (class="tableTotal") -->
  <tr>
    <td class="tableTotal">Total</td>
    <td class="width-30"></td>
    <td class="tableTotal nobreak">1.273 units</td>
    <td class="width-30"></td>
  </tr>
</table>
```

**Key identifiers used in parsing:**
- Table ID: starts with `datatable` (e.g., `datatable0`)
- Room rows: `id` starts with `detailrow_` (e.g., `detailrow_1_0_0`)
- Total row: `class` contains `tableTotal`
- Consumption format: `{number} units` (e.g., `108 units`, `1.273 units`)

## Next Steps After Testing

1. Update `api.py` with correct parsing logic
2. Test with multiple accounts if possible
3. Verify edge cases (empty rooms, missing data, etc.)
4. Update this document with actual HTML structure found
5. Consider adding screenshots of the data page to documentation
6. Add unit tests based on real HTML structure

## Contact

If you need help adjusting the parsing logic, please:
1. Save a copy of the HTML from the data page (remove personal info)
2. Open an issue with the HTML structure
3. I can help update the parsing logic accordingly

## Success Criteria

The integration is working correctly when:
- ✅ Authentication completes without errors
- ✅ Data page loads successfully
- ✅ All rooms are detected and parsed
- ✅ Consumption values are correct and match the website
- ✅ Sensors update every hour
- ✅ Re-authentication works when needed
- ✅ No errors in Home Assistant logs
