

import subprocess
import os

os.makedirs("outputs", exist_ok=True)

result = subprocess.run(
    ["python", "-m", "pytest", "tests", "-v"],
    capture_output=True,
    text=True
)

report = result.stdout + "\n" + result.stderr

with open(
    "outputs/test_report.txt",
    "w",
    encoding="utf-8"
) as file:
    file.write("TASK 2 APPROVAL ENFORCEMENT TEST REPORT\n")
    file.write("=" * 45 + "\n\n")
    file.write(report)

print(report)

if result.returncode == 0:
    print("\nALL TESTS PASSED")
else:
    print("\nSOME TESTS FAILED")

exit(result.returncode)

