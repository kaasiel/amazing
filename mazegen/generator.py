#!/usr/bin/env python3
# ########################################################################### #
#   shebang: 1                                                                #
#                                                          :::      ::::::::  #
#   generator.py                                         :+:      :+:    :+:  #
#                                                      +:+ +:+         +:+    #
#   By: belaindr <belaindr@student.42antananarivo.   +#+  +:+       +#+       #
#                                                  +#+#+#+#+#+   +#+          #
#   Created: 2026/07/28 08:19:42 by belaindr            #+#    #+#            #
#   Updated: 2026/07/28 13:51:16 by belaindr           ###   ########.fr      #
#                                                                             #
# ########################################################################### #


import sys
try:
    from pydantic import Field
    from pydantic import BaseModel, model_validator
except ImportError as e:
    print(e)
    sys.exit(1)


def config_Validator(config: dict[str, str]) -> None:
    mandatory = ['WIDTH', 'HEIGHT', 'ENTRY', 'EXIT', 'OUTPUT_FILE', 'PERFECT']
    # SEED, #ALGO
    for key in mandatory:
        if key not in config:
            print(f"Error: Missing required key {key}")
            sys.exit(1)


def Load_config(filename: str) -> dict[str, str]:
    config: dict[str, str] = {}
    try:
        with open(filename, mode="r") as file:
            for num, line in enumerate(file, 1):
                new_lines = line.strip()
                if not new_lines or line.strip():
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


class validate_value(BaseModel):
    width: int = Field(ge=0, le=100)
    height: int = Field(ge=0, le=100)
    entry: tuple[int, int] = Field()
    exit_maze: tuple[int, int] = Field()
    output_file: str = Field(min_length=4, max_length=15)
    perfect: bool = Field(default=True)

    @model_validator(mode='after')
    def second_validation(self) -> 'validate_value':
        if self.entry[0] >= self.height or self.entry[1] >= self.width:
            raise ValueError("Entry: x,y should be in the limits of the maze")
        if self.exit_maze[0] >= self.height or self.exit_maze[1] >= self.width:
            raise ValueError("Exit: x,y should be in the limits of the maze")
        if self.entry[0] < 0 or self.entry[1] < 0:
            raise ValueError("Entry: can't take negative numbers")
        if self.exit_maze[0] < 0 or self.exit_maze[1] < 0:
            raise ValueError("Exit: can't take negative numbers")
        if self.entry == self.exit_maze:
            raise ValueError(
                "Exit and entry cannot be at the same coordinates"
                )
        return self
