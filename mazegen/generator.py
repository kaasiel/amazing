# from typing import IO
import sys


def config_Validator(config: dict[str, str]) -> None:
    mandatory = ['WIDTH', 'HEIGHT', 'ENTRY', 'EXIT', 'OUTPUT_FILE', 'PERFECT']
    #SEED, #ALGO
    for key in mandatory:
        if key not in config:
            print(f"Error: Missing required key {key}")
            sys.exit(1)


def Load_config(filename: str) -> dict[str, str]:
    config: dict[str, str] = {}
    try:
        with open(filename, mode="r") as file:
            for num, line in enumerate(file, 1):
                line = line.strip()
                if not line or line.strip():
                    if not line or line.startswith("#"):
                        continue
                    if '=' not in line:
                        raise ValueError(f"Invalid format at line{num}")

                    key, value = line.split("=", 1)
                    config[key] = value

    except FileNotFoundError:
        print(f"Error: file '{filename}' not found")
        sys.exit(1)
    except OSError as error:
        print(f"Error reading file: {error}")
        sys.exit(1)

    config_Validator(config)
    return config


if __name__ == "__main__":
    try:
        result = Load_config(sys.argv[1])
        print(result)
    except Exception as e:
        print(e)
