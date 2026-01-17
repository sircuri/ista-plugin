#!/bin/bash

# HACS Validation Script
# This script validates that the repository structure is correct for HACS

echo "🔍 Validating HACS repository structure..."
echo ""

ERRORS=0

# Check required files at root
echo "Checking root files..."
for file in "hacs.json" "info.md" "README.md" "LICENSE"; do
    if [ -f "$file" ]; then
        echo "  ✓ $file"
    else
        echo "  ✗ $file - MISSING!"
        ERRORS=$((ERRORS + 1))
    fi
done

# Check custom_components structure
echo ""
echo "Checking custom_components/ista/..."
INTEGRATION_DIR="custom_components/ista"

if [ -d "$INTEGRATION_DIR" ]; then
    echo "  ✓ Directory exists"

    # Check required integration files
    for file in "__init__.py" "manifest.json" "sensor.py" "config_flow.py" "const.py" "api.py" "strings.json"; do
        if [ -f "$INTEGRATION_DIR/$file" ]; then
            echo "  ✓ $file"
        else
            echo "  ✗ $file - MISSING!"
            ERRORS=$((ERRORS + 1))
        fi
    done

    # Check translations
    if [ -d "$INTEGRATION_DIR/translations" ]; then
        echo "  ✓ translations/"
        if [ -f "$INTEGRATION_DIR/translations/en.json" ]; then
            echo "    ✓ en.json"
        else
            echo "    ✗ en.json - MISSING!"
            ERRORS=$((ERRORS + 1))
        fi
    else
        echo "  ✗ translations/ - MISSING!"
        ERRORS=$((ERRORS + 1))
    fi
else
    echo "  ✗ custom_components/ista/ - MISSING!"
    ERRORS=$((ERRORS + 1))
fi

# Check .github structure
echo ""
echo "Checking .github/..."
if [ -f ".github/workflows/validate.yaml" ]; then
    echo "  ✓ workflows/validate.yaml"
else
    echo "  ⚠ workflows/validate.yaml - Missing (optional but recommended)"
fi

# Validate JSON files
echo ""
echo "Validating JSON syntax..."

for json_file in "hacs.json" "$INTEGRATION_DIR/manifest.json" "$INTEGRATION_DIR/strings.json" "$INTEGRATION_DIR/translations"/*.json; do
    if [ -f "$json_file" ]; then
        if python3 -m json.tool "$json_file" > /dev/null 2>&1; then
            echo "  ✓ $json_file"
        else
            echo "  ✗ $json_file - INVALID JSON!"
            ERRORS=$((ERRORS + 1))
        fi
    fi
done

# Check manifest.json specific requirements
echo ""
echo "Checking manifest.json requirements..."
if [ -f "$INTEGRATION_DIR/manifest.json" ]; then
    # Check for required fields
    for field in "domain" "name" "documentation" "requirements" "codeowners" "config_flow" "iot_class" "version"; do
        if grep -q "\"$field\"" "$INTEGRATION_DIR/manifest.json"; then
            echo "  ✓ Field: $field"
        else
            echo "  ✗ Field: $field - MISSING!"
            ERRORS=$((ERRORS + 1))
        fi
    done

    # Check for placeholder values
    if grep -q "GITHUB_USERNAME\|yourusername" "$INTEGRATION_DIR/manifest.json"; then
        echo "  ✗ Contains placeholder values (GITHUB_USERNAME or yourusername)"
        ERRORS=$((ERRORS + 1))
    else
        echo "  ✓ No placeholder values found"
    fi
fi

# Summary
echo ""
echo "================================"
if [ $ERRORS -eq 0 ]; then
    echo "✅ All checks passed!"
    echo "Repository is ready for HACS"
    exit 0
else
    echo "❌ Found $ERRORS error(s)"
    echo "Please fix the issues above before publishing"
    exit 1
fi
