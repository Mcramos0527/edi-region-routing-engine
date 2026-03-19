"""
CLI entry point for the EDI Region Routing Engine.
"""

import sys
import os
import json

from src.services.routing_service import RoutingService
from src.services.audit_logger import audit_logger


def process_file(filepath: str):
    """Process a single EDI file."""
    if not os.path.exists(filepath):
        print(f"Error: File not found: {filepath}")
        sys.exit(1)

    with open(filepath, "r", encoding="utf-8") as f:
        raw_message = f.read()

    service = RoutingService()
    message_id = os.path.basename(filepath).replace(".edi", "")
    result = service.route_message(raw_message, message_id)

    if result:
        print(json.dumps(result.model_dump(mode="json"), indent=2, default=str))
    else:
        print(f"Failed to process: {filepath}")


def process_batch(input_dir: str):
    """Process all .edi files in a directory."""
    if not os.path.isdir(input_dir):
        print(f"Error: Directory not found: {input_dir}")
        sys.exit(1)

    edi_files = sorted(
        f for f in os.listdir(input_dir) if f.endswith(".edi")
    )

    if not edi_files:
        print(f"No .edi files found in {input_dir}")
        return

    service = RoutingService()
    print(f"Processing {len(edi_files)} EDI files...\n")

    for filename in edi_files:
        filepath = os.path.join(input_dir, filename)
        with open(filepath, "r", encoding="utf-8") as f:
            raw_message = f.read()

        message_id = filename.replace(".edi", "")
        result = service.route_message(raw_message, message_id)

        if result:
            status = "EXCEPTION" if result.was_exception else "STANDARD"
            if result.was_fallback:
                status = "FALLBACK"
            print(
                f"  {filename}: {result.country_code} → "
                f"{result.region_code} ({result.entity_name}) [{status}]"
            )

    print(f"\n--- Statistics ---")
    stats = service.get_statistics()
    print(json.dumps(stats, indent=2))


def main():
    """Main CLI handler."""
    if len(sys.argv) < 2:
        print("Usage:")
        print("  python -m src.main process --file <path.edi>")
        print("  python -m src.main batch --input-dir <directory>")
        sys.exit(1)

    command = sys.argv[1]

    if command == "process" and "--file" in sys.argv:
        idx = sys.argv.index("--file")
        filepath = sys.argv[idx + 1]
        process_file(filepath)
    elif command == "batch" and "--input-dir" in sys.argv:
        idx = sys.argv.index("--input-dir")
        input_dir = sys.argv[idx + 1]
        process_batch(input_dir)
    else:
        print(f"Unknown command: {command}")
        sys.exit(1)


if __name__ == "__main__":
    main()
