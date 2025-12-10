# Procedural City Generator Pro for Blender

![Blender](https://img.shields.io/badge/Blender-2.80%2B-orange)
![Version](https://img.shields.io/badge/Version-2.0.0-blue)
![License](https://img.shields.io/badge/License-MIT-yellow)

## Description

**Procedural City Generator Pro** is an advanced Blender add-on for generating realistic procedural cities with roads, parks, different building types, street lights, and more.

## Features

### City Generation
- **Multiple District Types**: Downtown, Commercial, Residential, Industrial, Mixed
- **5 Building Types**: Skyscrapers, Office buildings, Residential, Houses, Industrial
- **Road Network**: Automatic grid-based road system
- **Sidewalks**: Pedestrian walkways around blocks
- **Parks**: Green spaces with procedural trees
- **Street Lights**: Automatic lighting along roads

### Customization
- **Presets**: Village, Town, City, Metropolis
- **Seed Control**: Reproducible city generation
- **Building Variation**: Random size and rotation offsets
- **Color Variation**: Unique materials per building
- **Density Control**: Adjustable building placement probability

### Visual Features
- **Automatic Lighting**: Sun and fill lights
- **PBR Materials**: Principled BSDF shaders
- **Organized Collections**: Buildings, Roads, Parks, Lights separated

## Installation

### Method 1: Install as Add-on (Recommended)

1. Open Blender
2. Go to `Edit > Preferences > Add-ons`
3. Click `Install...`
4. Select `city_generator.py`
5. Enable the add-on by checking the checkbox

### Method 2: One-Click Launch (macOS)

Double-click `launch_city_generator.command` to open Blender with the add-on loaded.

### Method 3: Run from Text Editor

1. Open Blender
2. Go to `Scripting` workspace
3. Click `Open` and select `city_generator.py`
4. Click `Run Script`

## Usage

1. Open 3D Viewport
2. Press `N` to open the sidebar
3. Click on `City Generator` tab
4. Choose a preset or customize settings
5. Click `Generate City`

## Panel Sections

### Quick Preset
- **Village**: Small rural village (5x5 blocks)
- **Town**: Medium sized town (8x8 blocks)
- **City**: Large city (12x12 blocks)
- **Metropolis**: Massive metropolis (20x20 blocks)

### City Dimensions
| Parameter | Description | Default | Range |
|-----------|-------------|---------|-------|
| City Width | Blocks horizontally | 10 | 3-100 |
| City Depth | Blocks vertically | 10 | 3-100 |
| Block Size | Size of each block | 20 | 10-100 |
| Road Width | Width of roads | 4 | 2-20 |

### Building Settings
| Parameter | Description | Default | Range |
|-----------|-------------|---------|-------|
| District Type | Type of buildings | Mixed | 5 types |
| Density | Building probability | 0.75 | 0.1-1.0 |
| Min Height | Minimum height | 5 | 1-200 |
| Max Height | Maximum height | 80 | 1-500 |
| Building Variation | Size randomness | 0.3 | 0-1 |
| Color Variation | Color randomness | 0.2 | 0-1 |

### City Features
- **Roads**: Generate road network
- **Sidewalks**: Add walkways
- **Ground Plane**: Base ground
- **Scene Lighting**: Sun and fill lights
- **Parks**: Green spaces
- **Trees**: Procedural trees in parks
- **Street Lights**: Light poles

### Random Seed
- **Random Seed**: New seed each generation
- **Fixed Seed**: Use specific seed for reproducibility

## Building Types

| Type | Height | Width | Colors |
|------|--------|-------|--------|
| Skyscraper | Very tall | Narrow | Blue-grey |
| Office | Tall | Medium | Grey |
| Residential | Medium | Medium | Warm tones |
| House | Short | Small | Beige/cream |
| Industrial | Low | Wide | Dark grey |

## File Structure

```
maya/
├── city_generator.py              # Main add-on
├── launch_city_generator.command  # macOS launcher
└── README.md                      # Documentation
```

## Created Collections

- **City**: Parent collection
  - **CityBuildings**: All buildings
  - **CityRoads**: Roads and ground
  - **CityParks**: Parks and trees
  - **CityLights**: Sun, fill, street lights
  - **CityProps**: Sidewalks and decorations

## Tips

1. **Performance**: Start with smaller cities (10x10) for testing
2. **Seed**: Disable "Random Seed" to recreate the same city
3. **Districts**: Use "Downtown" for impressive skylines
4. **Variation**: Increase building/color variation for more organic look
5. **Viewport**: Use "Material Preview" mode to see colors

## Troubleshooting

### Panel Not Showing
Press `N` in 3D Viewport and look for "City Generator" tab.

### Slow Generation
Large cities (30x30+) take time. Progress is shown in the info bar.

### Black Buildings
Switch viewport shading to "Material Preview" or "Rendered".

## System Requirements

- **Blender**: 2.80 or later
- **Python**: 3.x (included with Blender)
- **RAM**: 8GB+ recommended for large cities

## Changelog

### v2.0.0
- Added road network system
- Added 5 district types
- Added 5 building types
- Added parks with trees
- Added street lights
- Added sidewalks
- Added presets (Village, Town, City, Metropolis)
- Added seed control
- Added building/color variation
- Organized into collections

### v1.0.0
- Initial release
- Basic building generation

## License

MIT License

---

**Happy City Building! 🏙️**
