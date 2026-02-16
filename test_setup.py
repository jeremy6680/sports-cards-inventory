import sys

def test_imports():
    print("Testing module imports...")

    try:
        import config
        print("✓ config.py imported successfully")
    except Exception as e:
        print(f"✗ config.py failed: {e}")
        return False

    try:
        import data_loader
        print("✓ data_loader.py imported successfully")
    except Exception as e:
        print(f"✗ data_loader.py failed: {e}")
        return False

    try:
        import data_cleaning
        print("✓ data_cleaning.py imported successfully")
    except Exception as e:
        print(f"✗ data_cleaning.py failed: {e}")
        return False

    try:
        import analysis
        print("✓ analysis.py imported successfully")
    except Exception as e:
        print(f"✗ analysis.py failed: {e}")
        return False

    try:
        import app
        print("✓ app.py imported successfully")
    except Exception as e:
        print(f"✗ app.py failed: {e}")
        return False

    return True

def test_structure():
    import os
    print("\nTesting project structure...")

    required_files = [
        'config.py',
        'data_loader.py',
        'data_cleaning.py',
        'analysis.py',
        'app.py',
        'requirements.txt',
        '.env.example',
        'README.md',
        'PROJECT_OVERVIEW.md',
    ]

    required_dirs = [
        'templates',
        'static',
        'static/css',
    ]

    required_templates = [
        'templates/index.html',
        'templates/error.html',
    ]

    required_static = [
        'static/css/style.css',
    ]

    all_good = True

    for file in required_files:
        if os.path.exists(file):
            print(f"✓ {file} exists")
        else:
            print(f"✗ {file} missing")
            all_good = False

    for dir in required_dirs:
        if os.path.isdir(dir):
            print(f"✓ {dir}/ exists")
        else:
            print(f"✗ {dir}/ missing")
            all_good = False

    for file in required_templates + required_static:
        if os.path.exists(file):
            print(f"✓ {file} exists")
        else:
            print(f"✗ {file} missing")
            all_good = False

    return all_good

if __name__ == "__main__":
    print("=" * 60)
    print("Sports Cards Inventory - Setup Test")
    print("=" * 60)

    imports_ok = test_imports()
    structure_ok = test_structure()

    print("\n" + "=" * 60)
    if imports_ok and structure_ok:
        print("✓ All tests passed!")
        print("\nNext steps:")
        print("1. Configure your .env file with Google Sheets credentials")
        print("2. Run: python3 data_loader.py")
        print("3. Run: python3 app.py")
        print("4. Visit: http://localhost:5000")
    else:
        print("✗ Some tests failed. Please check the output above.")
        sys.exit(1)
    print("=" * 60)
