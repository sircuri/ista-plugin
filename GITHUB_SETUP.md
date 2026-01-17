# GitHub Setup Guide for HACS

This guide will help you publish this integration to GitHub so it can be installed via HACS.

## Step 1: Initialize Git Repository

If not already done:

```bash
cd /Users/arjen/Repos/ista-plugin
git init
git add .
git commit -m "Initial commit: Ista Energy Monitor integration v1.0.0"
```

## Step 2: Create GitHub Repository

1. Go to [GitHub](https://github.com) and log in as **sircuri**
2. Click the "+" icon in the top right → "New repository"
3. Repository name: **ista-plugin**
4. Description: **Home Assistant integration for monitoring Ista heating consumption**
5. Choose: **Public** (required for HACS)
6. **Do NOT** initialize with README, .gitignore, or license (we already have these)
7. Click "Create repository"

## Step 3: Push to GitHub

```bash
# Add the GitHub remote
git remote add origin https://github.com/sircuri/ista-plugin.git

# Push the code
git branch -M main
git push -u origin main
```

## Step 4: Create a Release

Creating a release makes it easier for users to download specific versions:

### Option A: Via GitHub Website

1. Go to https://github.com/sircuri/ista-plugin
2. Click "Releases" (on the right sidebar)
3. Click "Create a new release"
4. Tag version: **v1.0.0**
5. Release title: **v1.0.0 - Initial Release**
6. Description:
   ```markdown
   ## First Release 🎉

   Initial release of the Ista Energy Monitor integration.

   ### Features
   - Monitor total heating consumption
   - Individual sensors for each room
   - Automatic hourly updates
   - Multi-language support (EN/NL)
   - Easy configuration through UI

   ### Installation
   Install via HACS by adding this repository as a custom integration.
   See [README](https://github.com/sircuri/ista-plugin/blob/main/README.md) for details.

   ### Verified HTML Structure
   Tested with actual Ista portal (mijn.ista.nl) on 2026-01-17.
   ```
7. Click "Publish release"

### Option B: Via Command Line

```bash
# Create and push a tag
git tag -a v1.0.0 -m "Initial release v1.0.0"
git push origin v1.0.0

# Then go to GitHub to create the release from the tag
```

## Step 5: Verify HACS Compatibility

Before adding to HACS, verify your repository structure:

```
ista-plugin/
├── .github/
│   ├── workflows/
│   │   └── validate.yaml          ✓
│   └── ISSUE_TEMPLATE/
│       ├── bug_report.md          ✓
│       └── feature_request.md     ✓
├── custom_components/
│   └── ista/
│       ├── __init__.py            ✓
│       ├── api.py                 ✓
│       ├── config_flow.py         ✓
│       ├── const.py               ✓
│       ├── manifest.json          ✓
│       ├── sensor.py              ✓
│       ├── strings.json           ✓
│       └── translations/          ✓
├── hacs.json                      ✓
├── info.md                        ✓
├── README.md                      ✓
└── LICENSE                        ✓
```

All required files are present! ✅

## Step 6: Test HACS Installation

1. Open your Home Assistant
2. Go to HACS → Integrations
3. Click the three dots (⋮) → Custom repositories
4. Add: `https://github.com/sircuri/ista-plugin`
5. Category: "Integration"
6. Click "Download"
7. Restart Home Assistant
8. Add the integration via Settings → Devices & Services

## Step 7: Enable GitHub Actions (Optional but Recommended)

The repository includes a validation workflow that will:
- Validate HACS compatibility
- Run Home Assistant's hassfest validation

This runs automatically on every push and pull request.

To see the results:
1. Go to https://github.com/sircuri/ista-plugin/actions
2. You'll see validation runs for each commit

## Step 8: Update Documentation (if needed)

If the GitHub repository name changes, update these files:
- `custom_components/ista/manifest.json`
- `README.md`
- `info.md`
- `CONTRIBUTING.md`

All currently set to: `https://github.com/sircuri/ista-plugin`

## Maintenance

### Creating New Releases

When you update the integration:

1. Update version in `custom_components/ista/manifest.json`
2. Update `CHANGELOG.md` with changes
3. Commit changes:
   ```bash
   git add .
   git commit -m "Release v1.1.0: Add new features"
   git push
   ```
4. Create a new release/tag:
   ```bash
   git tag -a v1.1.0 -m "Version 1.1.0"
   git push origin v1.1.0
   ```
5. Create release on GitHub with release notes

### Users Will Update Via HACS

Once users have installed your integration via HACS:
- HACS will notify them when new releases are available
- They can update with one click through the HACS UI

## Troubleshooting

### Repository Not Showing in HACS

- Ensure repository is **public**
- Check `hacs.json` exists at repository root
- Verify `custom_components/ista/` structure is correct
- Try refreshing HACS cache: HACS → ⋮ → Reload HACS

### Validation Fails

- Check GitHub Actions tab for error details
- Ensure all required files in `manifest.json` exist
- Validate JSON syntax in all `.json` files

## Next Steps

After setup:
1. Monitor [Issues](https://github.com/sircuri/ista-plugin/issues) for bug reports
2. Accept pull requests from contributors
3. Release updates as needed
4. Consider submitting to HACS default repositories (requires approval)

## Support

If you encounter issues:
- Check [HACS Documentation](https://hacs.xyz/)
- Review [Home Assistant Integration Documentation](https://developers.home-assistant.io/)
- Ask in [Home Assistant Community](https://community.home-assistant.io/)
