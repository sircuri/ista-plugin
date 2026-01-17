# Contributing to Ista Energy Monitor

Thank you for considering contributing to the Ista Energy Monitor integration for Home Assistant!

## How to Contribute

### Reporting Issues

If you encounter a problem with the integration:

1. Check if the issue already exists in the [Issues](https://github.com/yourusername/ista-plugin/issues) section
2. If not, create a new issue with:
   - A clear, descriptive title
   - Steps to reproduce the problem
   - Expected behavior vs actual behavior
   - Your Home Assistant version
   - Integration version
   - Relevant log entries from Home Assistant

### Suggesting Enhancements

Enhancement suggestions are welcome! Please:

1. Check if the suggestion already exists
2. Create a new issue describing:
   - The enhancement you'd like to see
   - Why this would be useful
   - Any implementation ideas you might have

### Code Contributions

#### Getting Started

1. Fork the repository
2. Clone your fork locally
3. Create a new branch for your feature or fix:
   ```bash
   git checkout -b feature/your-feature-name
   ```

#### Development Setup

1. Install Home Assistant in development mode (optional but recommended)
2. Copy the `custom_components/ista` folder to your Home Assistant `custom_components` directory
3. Make your changes
4. Test thoroughly

#### Code Style

- Follow PEP 8 style guidelines
- Use type hints where appropriate
- Add docstrings to functions and classes
- Keep functions focused and single-purpose
- Add comments for complex logic

#### Testing

Before submitting a pull request:

1. Test the integration in a real Home Assistant environment
2. Verify that authentication still works
3. Check that all sensors update correctly
4. Test with different account configurations if possible
5. Review Home Assistant logs for any errors or warnings

#### Submitting Changes

1. Commit your changes with clear, descriptive commit messages
2. Push to your fork
3. Create a pull request with:
   - A clear title
   - Description of changes
   - Reference to related issues (if any)
   - Screenshots (if relevant)

#### Pull Request Guidelines

- Keep changes focused on a single feature or fix
- Update documentation if needed
- Add your changes to CHANGELOG.md
- Ensure all tests pass
- Follow the existing code structure and patterns

## Areas for Contribution

Here are some areas where contributions would be especially valuable:

### High Priority

- Improved HTML parsing logic for different Ista portal layouts
- Better error handling and recovery
- Support for additional Ista portals (different countries)
- Automated testing framework

### Medium Priority

- Additional sensor types (e.g., water consumption if available)
- Energy dashboard integration
- Options flow for changing update interval
- Better handling of authentication token refresh

### Low Priority

- Additional language translations
- Custom Lovelace card specifically for Ista data
- Historical data analysis features

## Understanding the Codebase

### File Structure

```
custom_components/ista/
├── __init__.py          # Integration setup and coordinator
├── api.py               # Ista portal API client
├── config_flow.py       # Configuration UI flow
├── const.py             # Constants and configuration
├── manifest.json        # Integration metadata
├── sensor.py            # Sensor platform implementation
├── strings.json         # UI strings (English)
└── translations/        # Localized UI strings
    ├── en.json
    └── nl.json
```

### Key Components

1. **api.py**: Handles authentication and data retrieval
   - Uses aiohttp for HTTP requests
   - BeautifulSoup for HTML parsing
   - Session management for maintaining authentication

2. **sensor.py**: Defines sensor entities
   - IstaTotalSensor: Total consumption across all rooms
   - IstaRoomSensor: Individual room consumption

3. **config_flow.py**: Configuration UI
   - Validates credentials
   - Creates config entry

### Authentication Flow

1. Navigate to BASE_URL
2. Click login link to initiate OIDC flow
3. Submit credentials to Keycloak
4. Handle redirect back to Ista portal
5. Maintain session for data retrieval

### Data Retrieval

1. Navigate to DATA_URL
2. Parse HTML for consumption data
3. Extract room names, meter numbers, and values
4. Update sensor states

## Questions?

If you have questions about contributing, feel free to:
- Open an issue with the "question" label
- Reach out to the maintainers

## Code of Conduct

Be respectful and constructive in all interactions. This is a community project, and we want everyone to feel welcome to contribute.

## License

By contributing, you agree that your contributions will be licensed under the MIT License.
