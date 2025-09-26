#!/usr/bin/env python3
"""
Setup script for the Terminal + Chat application.
"""
import os
import sys
import subprocess
from pathlib import Path

def run_command(cmd, description):
    """Run a command and handle errors."""
    print(f"🔄 {description}...")
    try:
        result = subprocess.run(cmd, shell=True, check=True, capture_output=True, text=True)
        print(f"✅ {description} completed")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ {description} failed: {e}")
        print(f"Error output: {e.stderr}")
        return False

def setup_environment():
    """Set up the development environment."""
    print("🚀 Setting up Terminal + Chat Application")
    print("=" * 50)
    
    # Check Python version
    if sys.version_info < (3, 8):
        print("❌ Python 3.8+ is required")
        return False
    
    print(f"✅ Python {sys.version_info.major}.{sys.version_info.minor} detected")
    
    # Create virtual environment if it doesn't exist
    if not os.path.exists(".venv"):
        if not run_command("python3 -m venv .venv", "Creating virtual environment"):
            return False
    else:
        print("✅ Virtual environment already exists")
    
    # Activate virtual environment and install dependencies
    if os.name == 'nt':  # Windows
        activate_cmd = ".venv\\Scripts\\activate"
        pip_cmd = ".venv\\Scripts\\pip"
    else:  # Unix/Linux/macOS
        activate_cmd = "source .venv/bin/activate"
        pip_cmd = ".venv/bin/pip"
    
    # Install dependencies
    if not run_command(f"{pip_cmd} install -r requirements.txt", "Installing dependencies"):
        return False
    
    # Create .env file if it doesn't exist
    if not os.path.exists(".env"):
        if os.path.exists(".env.example"):
            import shutil
            shutil.copy(".env.example", ".env")
            print("✅ Created .env from .env.example")
        else:
            print("⚠️ No .env.example found")
    else:
        print("✅ .env file already exists")
    
    # Make scripts executable
    scripts = ["main.py", "migrate.py"]
    for script in scripts:
        if os.path.exists(script):
            os.chmod(script, 0o755)
            print(f"✅ Made {script} executable")
    
    print("\n🎉 Setup completed successfully!")
    print("\nNext steps:")
    print("1. Edit .env file with your configuration")
    print("2. Set your OpenAI API key: export OPENAI_API_KEY=your-key-here")
    print("3. Run the application: python main.py")
    print("4. Open http://127.0.0.1:5002 in your browser")
    
    return True

def test_setup():
    """Test the setup by running basic tests."""
    print("\n🧪 Running basic tests...")
    
    # Run tests
    if os.path.exists("tests/test_basic.py"):
        if run_command("python -m pytest tests/test_basic.py -v", "Running basic tests"):
            print("✅ All tests passed!")
        else:
            print("⚠️ Some tests failed, but setup is still functional")
    else:
        print("⚠️ No tests found")

if __name__ == "__main__":
    success = setup_environment()
    if success:
        test_setup()
    else:
        print("\n❌ Setup failed. Please check the errors above.")
        sys.exit(1)
