import time
from pathlib import Path


# ============================================================
# RansomGuard AI - Safe Ransomware Simulation
# ============================================================

# Folder monitored by the detection system
BASE_DIR = Path(__file__).resolve().parent

MONITORED_FOLDER = BASE_DIR / "monitored_folder"

MONITORED_FOLDER.mkdir(
    exist_ok=True
)


# ============================================================
# Test file
# ============================================================

file_path = (
    MONITORED_FOLDER /
    "invoice.pdf.locked"
)


# ============================================================
# Display information
# ============================================================

print()
print("=" * 60)
print("              RANSOMGUARD AI")
print("              SAFE TEST SIMULATION")
print("=" * 60)
print()

print("Monitoring folder:")
print(MONITORED_FOLDER)
print()


# ============================================================
# Simulate download connection
# ============================================================

print("Connecting to download source...")

time.sleep(2)

print("Connection established.")
print()


# ============================================================
# Simulate download progress
# ============================================================

for progress in range(0, 101, 20):

    print(
        f"Downloading... {progress}%"
    )

    time.sleep(1)


# ============================================================
# Create harmless test file
# ============================================================

print()
print("Creating test file...")

with open(
    file_path,
    "w",
    encoding="utf-8"
) as file:

    file.write(
        "RansomGuard AI safe test file.\n\n"
        "This file contains NO malware.\n\n"
        "It is only used to test ransomware "
        "behaviour detection."
    )


# ============================================================
# Finished
# ============================================================

print()
print("=" * 60)
print("DOWNLOAD COMPLETED")
print("=" * 60)

print()

print("Test file created:")

print(file_path)

print()

print("Expected detector result:")
print("Suspicious file detected")
print("Risk Score: 40")
print("Risk Level: SUSPICIOUS")

print()

print("Check the RansomGuard dashboard.")

print()