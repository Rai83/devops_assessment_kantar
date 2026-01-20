#!/usr/bin/env python3
"""
Terraform configuration validation script
"""

import subprocess
import sys
import json
from pathlib import Path


def validate_terraform(terraform_dir):
    """Validate Terraform configuration"""
    try:
        # Initialize Terraform
        print("Initializing Terraform...")
        subprocess.run(
            ["terraform", "init"],
            cwd=terraform_dir,
            check=True,
            capture_output=True
        )

        # Validate configuration
        print("Validating Terraform configuration...")
        result = subprocess.run(
            ["terraform", "validate", "-json"],
            cwd=terraform_dir,
            capture_output=True,
            text=True
        )

        if result.returncode != 0:
            print("Validation failed:")
            print(result.stderr)
            return False

        # Parse validation output
        if result.stdout:
            validation_output = json.loads(result.stdout)
            if validation_output.get("valid"):
                print("✓ Terraform configuration is valid")
                return True
            else:
                print("✗ Terraform configuration is invalid")
                return False

        return True

    except subprocess.CalledProcessError as e:
        print(f"Error: {e}")
        return False
    except Exception as e:
        print(f"Unexpected error: {e}")
        return False


if __name__ == "__main__":
    terraform_dir = Path(__file__).parent.parent / "terraform"
    if validate_terraform(str(terraform_dir)):
        sys.exit(0)
    else:
        sys.exit(1)
