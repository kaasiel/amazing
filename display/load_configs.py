#!/usr/bin/env python3
"""Load, validate, convert configuration from file.

Reads a key=value configuration file, parse it into dictionary,
converts values to their appropriate data types, validates the values against
a Pydantic model. Raises ConfigLoadError for any missing keys, malformed lines,
or values that fail validation.
"""

import sys
from typing import Any

try:
    from pydantic import Field, ValidationError
    from pydantic import BaseModel, model_validator
except ImportError as e:
    print(e)
    sys.exit(1)


class ConfigLoadError(Exception):
    """Raised when a configuration file fails to load or validate."""
    ...


def config_validator(config: dict[str, str]) -> None:
    """Validate configuration.

    Checks that all mandatory keys are present in the configuration.

    Args:
        config: A dict of configuration keys to their values.

    Raises:
        ConfigLoadError: If config is missing mandatory keys.
    """
    mandatory = ['WIDTH', 'HEIGHT', 'ENTRY', 'EXIT', 'OUTPUT_FILE', 'PERFECT']
    for key in mandatory:
        if key not in config:
            raise ConfigLoadError(f"Error: Missing required key {key}")


def verify_optional(config: dict[str, str]) -> dict[str, str]:
    """Validate optional configuration.

    Checks that all optional mandatory keys are present in the configuration.
    Args:
        config: A dict of configuration keys to their values.

    Returns:
        Dictionary containing the valid optional key and its value.
    """
    optional = ['SEED', 'ALGO']
    bonuses: dict[str, str] = {}
    for key in optional:
        if key in config:
            bonuses[key] = config[key]
    return bonuses


def load_config(filename: str) -> dict[str, str]:
    """Parse a configuration file into a dictionary of string key-value pairs.

    Args:
        filename: Path to a .txt file containing configuration in key=value
    format, one pair per line.

    Returns:
        A dictionary mapping each configuration key to its value.

    Raises:
        FileNotFoundError: If file is not found.
        PermissionError: If file can't be opened.
        OSError: If file can't be read.
        ConfigLoadError: If a line is not in key=value format, or if a key
    appears more than once.
    """
    try:
        with open(filename, mode="r") as file:
            lines = file.readlines()
    except FileNotFoundError:
        raise ConfigLoadError(f"Error: file '{filename}' not found")
    except PermissionError:
        raise ConfigLoadError(f"{filename} can't be opened: Permission denied")
    except OSError as error:
        raise ConfigLoadError(f"Error reading file: {error}")

    config: dict[str, str] = {}
    errors: list[str] = []
    for num, line in enumerate(lines, 1):
        new_line = line.strip()

        if not new_line:
            continue

        if new_line.startswith("#"):
            continue

        if "=" not in new_line:
            errors.append(f"Invalid format at line {num}")
            continue

        key, value = new_line.split("=", 1)
        key = key.strip()
        value = value.strip()

        if not key:
            errors.append(f"Line {num}: missing key before '=' ")
            continue

        if key in config:
            errors.append("Key already exists")
            continue

        config[key] = value

    if errors:
        raise ConfigLoadError(
            f"Found {len(errors)}"
            f"error(s) in '{filename}':\n" + "\n".join(errors)
        )

    return config


def convert_config(config: dict[str, str]) -> dict[str, Any]:
    """Convert values of configuration to their corresponding data type.

    Args:
        config: A dictionary mapping each configuration key to its value.

    Returns:
        A dictionary mapping each configuration key to its value, converted
        to the appropriate data type (e.g. int, bool, float).

    Raises:
        ValueError:  If a value cannot be converted to its expected type.
        ConfigLoadError: If conversion errors are found.
    """
    new_config: dict[str, Any] = {}
    errors: list[str] = []

    for key, value in config.items():
        if key in ["WIDTH", "HEIGHT", "SEED"]:
            try:
                new_config[key] = int(value)
            except ValueError as exc:
                errors.append(f"{exc}")

        elif key == "PERFECT":
            new_value = value.lower()
            if new_value in ["true", "yes", "1"]:
                new_config[key] = True
            elif new_value in ["false", "no", "0"]:
                new_config[key] = False
            else:
                errors.append(f"Invalid boolean for {key}: '{value}'."
                              " Expected True/False.")

        elif key in ["ENTRY", "EXIT"]:
            try:
                value1, value2 = value.split(",")
                new_config[key] = (int(value1), int(value2))
            except ValueError:
                errors.append(f"Invalid coordinate for {key}: '{value}'."
                              "Expected format 'x,y'.")
        else:
            new_config[key] = value

    if errors:
        raise ConfigLoadError(
            f"Found {len(errors)} conversion error(s):\n" + "\n".join(errors)
            )

    return new_config


class Validate_value(BaseModel):
    """Validate configuration values against their expected types and rules.

    Defines the expected configuration keys as fields, using the base
    model's validation to check that each value matches its declared
    type and constraints when the configuration is loaded.

    Attributes:
        width: The number of columns in the grid.
        height: The number of rows in the grid.
        entry: Entry coordinates  (x, y)
        exit_maze: Exit coordinates (x, y)
        output_file: Path where the hexadecimal wall representation the entry,
        exit and the direction maze output is written.
        seed: Random seed used to make maze generation reproducible.
        algo: Name of the algorithm used to generate the maze.
    """
    width: int = Field(ge=6, le=100)
    height: int = Field(ge=5, le=100)
    entry: tuple[int, int] = Field()
    exit_maze: tuple[int, int] = Field()
    output_file: str = Field(default="output_maze.txt",
                             min_length=4, max_length=15)
    perfect: bool = Field(default=True)
    seed: int | None = Field(ge=0, le=100, default=None)
    algo: str = Field(default="DFS")

    @model_validator(mode='after')
    def second_validation(self) -> 'Validate_value':
        """Validate attributes after the model is constructed.

        Checks that entry and exit_maze coordinates are within grid bounds
        (0 <= x < width, 0 <= y < height).
        Checks that width and height are both greater than 7.

        Returns:
            The validated model instance.

        Raises:
            ValueError: If any attribute fails its validation check.
        """
        if self.entry[0] >= self.width or self.entry[1] >= self.height:
            raise ValueError("Entry: x,y should be in the limits of the maze")
        if self.exit_maze[0] >= self.width or self.exit_maze[1] >= self.height:
            raise ValueError("Exit: x,y should be in the limits of the maze")
        if self.entry[0] < 0 or self.entry[1] < 0:
            raise ValueError("Entry: can't take negative numbers")
        if self.exit_maze[0] < 0 or self.exit_maze[1] < 0:
            raise ValueError("Exit: can't take negative numbers")
        if self.entry == self.exit_maze:
            raise ValueError(
                "Exit and entry cannot be at the same coordinates"
                )
        if self.width < 7:
            raise ValueError("Width too small, can not print 42 pattern!")
        if self.height < 7:
            raise ValueError("Height too small, can not print 42 pattern!")
        if self.algo != "DFS" and self.algo != "PRIM":
            raise ValueError("Wrong algorithm it's either DFS or PRIM!")
        return self


def convert_conifg(config: dict[str, str]) -> dict[str, Any]:
    new_config: dict[str, Any] = {}
    errors: list[str] = []

    for key, value in config.items():
        if key in ["WIDTH", "HEIGHT", "SEED"]:
            try:
                new_config[key] = int(value)
            except ValueError as exc:
                errors.append(f"{exc}")

        elif key == "PERFECT":
            new_value = value.lower()
            if new_value in ["true", "yes", "1",]:
                new_config[key] = True
            elif new_value in ["false", "no", "0"]:
                new_config[key] = False
            else:
                errors.append(f"Invalid boolean for {key}: '{value}'."
                              " Expected True/False.")

        elif key in ["ENTRY", "EXIT"]:
            try:
                value1, value2 = value.split(",")
                # tuple[int, int]
                new_config[key] = (int(value1), int(value2))
            except ValueError:
                errors.append(f"Invalid coordinate for {key}: '{value}'."
                              "Expected format 'x,y'.")
        else:
            new_config[key] = value

    if errors:
        raise ConfigLoadError(
            f"Found {len(errors)} conversion error(s):\n" + "\n".join(errors)
            )

    return new_config


def get_maze_config(filename: str) -> Validate_value:
    try:
        first_config = load_config(filename)
        config_validator(first_config)
        config_to_use = convert_conifg(first_config)

        validated = Validate_value(
            width=config_to_use["WIDTH"],
            height=config_to_use["HEIGHT"],
            entry=config_to_use["ENTRY"],
            exit_maze=config_to_use["EXIT"],
            output_file=config_to_use["OUTPUT_FILE"],
            perfect=config_to_use.get("PERFECT", True),
            seed=config_to_use.get("SEED"),
            algo=config_to_use.get("ALGO", "DFS")
        )
        return validated

    except ConfigLoadError as error:
        print(error)
        sys.exit(1)
    except ValidationError as error:
        print(error.errors()[0]['msg'])
        sys.exit(1)
