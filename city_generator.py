bl_info = {
    "name": "Procedural City Generator Pro",
    "author": "Procedural Tools",
    "version": (2, 0, 0),
    "blender": (2, 80, 0),
    "location": "View3D > Sidebar > City Generator",
    "description": "Advanced procedural city generation with roads, parks, districts and more",
    "category": "Add Mesh",
}

import bpy
import random
import math
from mathutils import Vector
from bpy.props import IntProperty, FloatProperty, BoolProperty, EnumProperty, FloatVectorProperty
from bpy.types import Operator, Panel, PropertyGroup


BUILDING_TYPES = {
    'SKYSCRAPER': {'height_mult': (1.5, 2.5), 'width_mult': (0.6, 0.8), 'color_range': [(0.3, 0.35, 0.4), (0.5, 0.55, 0.6)]},
    'OFFICE': {'height_mult': (0.8, 1.2), 'width_mult': (0.7, 0.9), 'color_range': [(0.4, 0.4, 0.45), (0.6, 0.6, 0.65)]},
    'RESIDENTIAL': {'height_mult': (0.3, 0.6), 'width_mult': (0.5, 0.7), 'color_range': [(0.6, 0.5, 0.4), (0.8, 0.7, 0.6)]},
    'HOUSE': {'height_mult': (0.1, 0.25), 'width_mult': (0.4, 0.6), 'color_range': [(0.7, 0.65, 0.6), (0.9, 0.85, 0.8)]},
    'INDUSTRIAL': {'height_mult': (0.2, 0.5), 'width_mult': (0.8, 0.95), 'color_range': [(0.25, 0.25, 0.25), (0.4, 0.4, 0.4)]},
}

DISTRICT_TYPES = [
    ('DOWNTOWN', 'Downtown', 'Tall skyscrapers and office buildings'),
    ('COMMERCIAL', 'Commercial', 'Mixed office and retail buildings'),
    ('RESIDENTIAL', 'Residential', 'Houses and apartment buildings'),
    ('INDUSTRIAL', 'Industrial', 'Warehouses and factories'),
    ('MIXED', 'Mixed', 'Random mix of all building types'),
]

PRESETS = [
    ('CUSTOM', 'Custom', 'Use custom settings'),
    ('VILLAGE', 'Village', 'Small rural village'),
    ('TOWN', 'Town', 'Medium sized town'),
    ('CITY', 'City', 'Large city'),
    ('METROPOLIS', 'Metropolis', 'Massive metropolis'),
]


class CityGeneratorProperties(PropertyGroup):
    preset: EnumProperty(
        name="Preset",
        items=PRESETS,
        default='CUSTOM',
        description="Quick preset for city size"
    )
    city_width: IntProperty(
        name="City Width",
        description="Number of blocks in width",
        default=10,
        min=3,
        max=100
    )
    city_depth: IntProperty(
        name="City Depth",
        description="Number of blocks in depth",
        default=10,
        min=3,
        max=100
    )
    block_size: FloatProperty(
        name="Block Size",
        description="Size of each city block",
        default=20.0,
        min=10.0,
        max=100.0
    )
    road_width: FloatProperty(
        name="Road Width",
        description="Width of roads between blocks",
        default=4.0,
        min=2.0,
        max=20.0
    )
    density: FloatProperty(
        name="Building Density",
        description="Probability of placing a building",
        default=0.75,
        min=0.1,
        max=1.0,
        subtype='FACTOR'
    )
    min_height: FloatProperty(
        name="Min Height",
        description="Minimum building height",
        default=5.0,
        min=1.0,
        max=200.0
    )
    max_height: FloatProperty(
        name="Max Height",
        description="Maximum building height",
        default=80.0,
        min=1.0,
        max=500.0
    )
    district_type: EnumProperty(
        name="District Type",
        items=DISTRICT_TYPES,
        default='MIXED',
        description="Type of buildings to generate"
    )
    seed: IntProperty(
        name="Seed",
        description="Random seed for reproducible cities",
        default=42,
        min=0,
        max=999999
    )
    use_random_seed: BoolProperty(
        name="Random Seed",
        description="Use random seed each generation",
        default=True
    )
    enable_roads: BoolProperty(
        name="Roads",
        description="Generate road network",
        default=True
    )
    enable_sidewalks: BoolProperty(
        name="Sidewalks",
        description="Generate sidewalks along roads",
        default=True
    )
    enable_parks: BoolProperty(
        name="Parks",
        description="Generate parks with trees",
        default=True
    )
    park_probability: FloatProperty(
        name="Park Probability",
        description="Chance of a block being a park",
        default=0.1,
        min=0.0,
        max=0.5,
        subtype='FACTOR'
    )
    enable_trees: BoolProperty(
        name="Trees",
        description="Add trees to parks and sidewalks",
        default=True
    )
    enable_street_lights: BoolProperty(
        name="Street Lights",
        description="Add street lights along roads",
        default=True
    )
    enable_ground: BoolProperty(
        name="Ground Plane",
        description="Generate ground plane",
        default=True
    )
    enable_lighting: BoolProperty(
        name="Scene Lighting",
        description="Add sun and ambient lighting",
        default=True
    )
    building_variation: FloatProperty(
        name="Building Variation",
        description="Amount of random variation in buildings",
        default=0.3,
        min=0.0,
        max=1.0,
        subtype='FACTOR'
    )
    color_variation: FloatProperty(
        name="Color Variation",
        description="Amount of color variation between buildings",
        default=0.2,
        min=0.0,
        max=1.0,
        subtype='FACTOR'
    )


def get_or_create_collection(name, parent=None):
    if name in bpy.data.collections:
        return bpy.data.collections[name]
    
    collection = bpy.data.collections.new(name)
    if parent:
        parent.children.link(collection)
    else:
        bpy.context.scene.collection.children.link(collection)
    return collection


def create_material(name, base_color, roughness=0.8, metallic=0.0):
    if name in bpy.data.materials:
        mat = bpy.data.materials[name]
        bsdf = mat.node_tree.nodes.get("Principled BSDF")
        if bsdf:
            bsdf.inputs["Base Color"].default_value = (*base_color, 1.0)
        return mat
    
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = (*base_color, 1.0)
        bsdf.inputs["Roughness"].default_value = roughness
        bsdf.inputs["Metallic"].default_value = metallic
    return mat


def vary_color(base_color, variation):
    return tuple(
        max(0, min(1, c + random.uniform(-variation, variation)))
        for c in base_color
    )


def link_to_collection(obj, collection):
    for coll in obj.users_collection:
        coll.objects.unlink(obj)
    collection.objects.link(obj)


def create_building(collection, pos, size, height, building_type, color_variation):
    type_info = BUILDING_TYPES.get(building_type, BUILDING_TYPES['OFFICE'])
    
    color_range = type_info['color_range']
    base_color = tuple(
        random.uniform(color_range[0][i], color_range[1][i])
        for i in range(3)
    )
    final_color = vary_color(base_color, color_variation * 0.1)
    
    bpy.ops.mesh.primitive_cube_add(size=1, location=(pos[0], pos[1], height / 2))
    building = bpy.context.active_object
    building.name = f"Building_{building_type}"
    building.scale = (size[0], size[1], height)
    
    mat = create_material(f"Mat_{building.name}", final_color, roughness=0.7)
    if building.data.materials:
        building.data.materials[0] = mat
    else:
        building.data.materials.append(mat)
    
    link_to_collection(building, collection)
    return building


def create_building_with_base(collection, pos, lot_size, min_h, max_h, building_type, variation, color_var):
    type_info = BUILDING_TYPES.get(building_type, BUILDING_TYPES['OFFICE'])
    
    height_mult = random.uniform(*type_info['height_mult'])
    width_mult = random.uniform(*type_info['width_mult'])
    
    base_height = random.uniform(min_h, max_h)
    height = base_height * height_mult
    
    base_size = lot_size * width_mult
    size_var = 1 + random.uniform(-variation, variation) * 0.3
    width = base_size * size_var
    depth = base_size * random.uniform(0.8, 1.2) * size_var
    
    offset_x = random.uniform(-lot_size * 0.1, lot_size * 0.1)
    offset_y = random.uniform(-lot_size * 0.1, lot_size * 0.1)
    final_pos = (pos[0] + offset_x, pos[1] + offset_y)
    
    building = create_building(collection, final_pos, (width, depth), height, building_type, color_var)
    
    rotation = random.uniform(-3, 3)
    building.rotation_euler.z = math.radians(rotation)
    
    if building_type == 'SKYSCRAPER' and random.random() > 0.5:
        antenna_height = height * random.uniform(0.05, 0.15)
        bpy.ops.mesh.primitive_cylinder_add(
            radius=0.3,
            depth=antenna_height,
            location=(final_pos[0], final_pos[1], height + antenna_height / 2)
        )
        antenna = bpy.context.active_object
        antenna.name = "Antenna"
        link_to_collection(antenna, collection)
    
    return building


def create_road_segment(collection, start, end, width, material):
    center = ((start[0] + end[0]) / 2, (start[1] + end[1]) / 2)
    
    if start[0] == end[0]:
        length = abs(end[1] - start[1])
        rotation = 0
    else:
        length = abs(end[0] - start[0])
        rotation = math.pi / 2
    
    bpy.ops.mesh.primitive_plane_add(size=1, location=(center[0], center[1], 0.01))
    road = bpy.context.active_object
    road.name = "Road"
    road.scale = (width, length, 1)
    road.rotation_euler.z = rotation
    
    if road.data.materials:
        road.data.materials[0] = material
    else:
        road.data.materials.append(material)
    
    link_to_collection(road, collection)
    return road


def create_road_network(collection, city_width, city_depth, block_size, road_width):
    road_mat = create_material("RoadMaterial", (0.1, 0.1, 0.1), roughness=0.9)
    
    total_width = city_width * (block_size + road_width)
    total_depth = city_depth * (block_size + road_width)
    start_x = -total_width / 2
    start_y = -total_depth / 2
    
    for i in range(city_width + 1):
        x = start_x + i * (block_size + road_width) + block_size / 2 + road_width / 2
        create_road_segment(
            collection,
            (x, start_y),
            (x, start_y + total_depth),
            road_width,
            road_mat
        )
    
    for j in range(city_depth + 1):
        y = start_y + j * (block_size + road_width) + block_size / 2 + road_width / 2
        create_road_segment(
            collection,
            (start_x, y),
            (start_x + total_width, y),
            road_width,
            road_mat
        )


def create_sidewalk(collection, pos, size, material):
    bpy.ops.mesh.primitive_plane_add(size=1, location=(pos[0], pos[1], 0.02))
    sidewalk = bpy.context.active_object
    sidewalk.name = "Sidewalk"
    sidewalk.scale = (size[0], size[1], 1)
    
    if sidewalk.data.materials:
        sidewalk.data.materials[0] = material
    else:
        sidewalk.data.materials.append(material)
    
    link_to_collection(sidewalk, collection)
    return sidewalk


def create_tree(collection, pos, size=1.0):
    trunk_height = size * random.uniform(1.5, 2.5)
    trunk_radius = size * 0.15
    
    bpy.ops.mesh.primitive_cylinder_add(
        radius=trunk_radius,
        depth=trunk_height,
        location=(pos[0], pos[1], trunk_height / 2)
    )
    trunk = bpy.context.active_object
    trunk.name = "TreeTrunk"
    
    trunk_mat = create_material("TrunkMaterial", (0.3, 0.2, 0.1), roughness=0.9)
    if trunk.data.materials:
        trunk.data.materials[0] = trunk_mat
    else:
        trunk.data.materials.append(trunk_mat)
    
    link_to_collection(trunk, collection)
    
    foliage_radius = size * random.uniform(1.0, 1.5)
    foliage_height = size * random.uniform(2.0, 3.0)
    
    bpy.ops.mesh.primitive_cone_add(
        radius1=foliage_radius,
        radius2=0,
        depth=foliage_height,
        location=(pos[0], pos[1], trunk_height + foliage_height / 2 - 0.3)
    )
    foliage = bpy.context.active_object
    foliage.name = "TreeFoliage"
    
    green_var = random.uniform(-0.1, 0.1)
    foliage_mat = create_material(
        f"FoliageMaterial_{random.randint(0, 999)}",
        (0.1 + green_var, 0.4 + green_var, 0.1),
        roughness=0.8
    )
    if foliage.data.materials:
        foliage.data.materials[0] = foliage_mat
    else:
        foliage.data.materials.append(foliage_mat)
    
    link_to_collection(foliage, collection)


def create_park(collection, pos, size, enable_trees):
    grass_mat = create_material("GrassMaterial", (0.2, 0.5, 0.15), roughness=0.95)
    
    bpy.ops.mesh.primitive_plane_add(size=1, location=(pos[0], pos[1], 0.01))
    park = bpy.context.active_object
    park.name = "Park"
    park.scale = (size * 0.9, size * 0.9, 1)
    
    if park.data.materials:
        park.data.materials[0] = grass_mat
    else:
        park.data.materials.append(grass_mat)
    
    link_to_collection(park, collection)
    
    if enable_trees:
        num_trees = random.randint(3, 8)
        for _ in range(num_trees):
            tree_x = pos[0] + random.uniform(-size * 0.35, size * 0.35)
            tree_y = pos[1] + random.uniform(-size * 0.35, size * 0.35)
            create_tree(collection, (tree_x, tree_y), random.uniform(0.8, 1.5))


def create_street_light(collection, pos):
    pole_height = 6.0
    
    bpy.ops.mesh.primitive_cylinder_add(
        radius=0.1,
        depth=pole_height,
        location=(pos[0], pos[1], pole_height / 2)
    )
    pole = bpy.context.active_object
    pole.name = "LightPole"
    
    pole_mat = create_material("PoleMaterial", (0.2, 0.2, 0.2), roughness=0.5, metallic=0.8)
    if pole.data.materials:
        pole.data.materials[0] = pole_mat
    else:
        pole.data.materials.append(pole_mat)
    
    link_to_collection(pole, collection)
    
    light_data = bpy.data.lights.new(name="StreetLight", type='POINT')
    light_data.energy = 100
    light_data.color = (1.0, 0.9, 0.7)
    light_data.shadow_soft_size = 0.5
    
    light_obj = bpy.data.objects.new(name="StreetLight", object_data=light_data)
    light_obj.location = (pos[0], pos[1], pole_height - 0.3)
    collection.objects.link(light_obj)


def create_ground(collection, width, depth):
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, 0))
    ground = bpy.context.active_object
    ground.name = "Ground"
    ground.scale = (width * 1.2, depth * 1.2, 1)
    
    ground_mat = create_material("GroundMaterial", (0.15, 0.15, 0.15), roughness=0.95)
    if ground.data.materials:
        ground.data.materials[0] = ground_mat
    else:
        ground.data.materials.append(ground_mat)
    
    link_to_collection(ground, collection)
    return ground


def create_scene_lighting(collection):
    sun_data = bpy.data.lights.new(name="CitySun", type='SUN')
    sun_data.energy = 5.0
    sun_data.color = (1.0, 0.95, 0.85)
    sun_data.angle = math.radians(1.0)
    
    sun_obj = bpy.data.objects.new(name="CitySun", object_data=sun_data)
    sun_obj.rotation_euler = (math.radians(50), math.radians(15), math.radians(60))
    collection.objects.link(sun_obj)
    
    fill_data = bpy.data.lights.new(name="CityFill", type='SUN')
    fill_data.energy = 1.5
    fill_data.color = (0.6, 0.75, 1.0)
    
    fill_obj = bpy.data.objects.new(name="CityFill", object_data=fill_data)
    fill_obj.rotation_euler = (math.radians(120), math.radians(-30), math.radians(-45))
    collection.objects.link(fill_obj)
    
    if hasattr(bpy.context.scene, 'world') and bpy.context.scene.world:
        world = bpy.context.scene.world
        world.use_nodes = True
        bg = world.node_tree.nodes.get('Background')
        if bg:
            bg.inputs['Color'].default_value = (0.4, 0.5, 0.7, 1.0)
            bg.inputs['Strength'].default_value = 0.5


def get_building_type_for_district(district):
    if district == 'DOWNTOWN':
        types = ['SKYSCRAPER', 'SKYSCRAPER', 'OFFICE', 'OFFICE']
    elif district == 'COMMERCIAL':
        types = ['OFFICE', 'OFFICE', 'RESIDENTIAL', 'SKYSCRAPER']
    elif district == 'RESIDENTIAL':
        types = ['RESIDENTIAL', 'RESIDENTIAL', 'HOUSE', 'HOUSE', 'HOUSE']
    elif district == 'INDUSTRIAL':
        types = ['INDUSTRIAL', 'INDUSTRIAL', 'INDUSTRIAL', 'OFFICE']
    else:
        types = list(BUILDING_TYPES.keys())
    
    return random.choice(types)


def apply_preset(props, preset):
    if preset == 'VILLAGE':
        props.city_width = 5
        props.city_depth = 5
        props.block_size = 15.0
        props.density = 0.5
        props.min_height = 3.0
        props.max_height = 15.0
        props.district_type = 'RESIDENTIAL'
        props.park_probability = 0.2
    elif preset == 'TOWN':
        props.city_width = 8
        props.city_depth = 8
        props.block_size = 18.0
        props.density = 0.65
        props.min_height = 5.0
        props.max_height = 30.0
        props.district_type = 'MIXED'
        props.park_probability = 0.15
    elif preset == 'CITY':
        props.city_width = 12
        props.city_depth = 12
        props.block_size = 22.0
        props.density = 0.8
        props.min_height = 10.0
        props.max_height = 80.0
        props.district_type = 'COMMERCIAL'
        props.park_probability = 0.1
    elif preset == 'METROPOLIS':
        props.city_width = 20
        props.city_depth = 20
        props.block_size = 25.0
        props.density = 0.9
        props.min_height = 20.0
        props.max_height = 150.0
        props.district_type = 'DOWNTOWN'
        props.park_probability = 0.05


def delete_collection_recursive(collection):
    for obj in list(collection.objects):
        bpy.data.objects.remove(obj, do_unlink=True)
    
    for child in list(collection.children):
        delete_collection_recursive(child)
    
    bpy.data.collections.remove(collection)


def clear_city():
    collections_to_remove = ["City", "CityBuildings", "CityRoads", "CityParks", "CityLights", "CityProps"]
    for coll_name in collections_to_remove:
        if coll_name in bpy.data.collections:
            delete_collection_recursive(bpy.data.collections[coll_name])
    
    for mat in list(bpy.data.materials):
        if mat.name.startswith(("Mat_", "Road", "Ground", "Grass", "Trunk", "Foliage", "Pole", "Sidewalk")):
            bpy.data.materials.remove(mat)


class CITYGEN_OT_apply_preset(Operator):
    bl_idname = "citygen.apply_preset"
    bl_label = "Apply Preset"
    bl_description = "Apply selected preset settings"
    bl_options = {'REGISTER', 'UNDO'}
    
    def execute(self, context):
        props = context.scene.city_generator
        if props.preset != 'CUSTOM':
            apply_preset(props, props.preset)
            self.report({'INFO'}, f"Applied {props.preset} preset")
        return {'FINISHED'}


class CITYGEN_OT_generate(Operator):
    bl_idname = "citygen.generate"
    bl_label = "Generate City"
    bl_description = "Generate a procedural city with all selected features"
    bl_options = {'REGISTER', 'UNDO'}
    
    def execute(self, context):
        props = context.scene.city_generator
        
        if props.min_height > props.max_height:
            self.report({'ERROR'}, "Minimum height cannot exceed maximum height!")
            return {'CANCELLED'}
        
        if props.use_random_seed:
            seed = random.randint(0, 999999)
        else:
            seed = props.seed
        random.seed(seed)
        
        clear_city()
        
        city_collection = get_or_create_collection("City")
        buildings_collection = get_or_create_collection("CityBuildings", city_collection)
        roads_collection = get_or_create_collection("CityRoads", city_collection)
        parks_collection = get_or_create_collection("CityParks", city_collection)
        lights_collection = get_or_create_collection("CityLights", city_collection)
        props_collection = get_or_create_collection("CityProps", city_collection)
        
        total_width = props.city_width * (props.block_size + props.road_width)
        total_depth = props.city_depth * (props.block_size + props.road_width)
        start_x = -total_width / 2
        start_y = -total_depth / 2
        
        total_blocks = props.city_width * props.city_depth
        bpy.context.window_manager.progress_begin(0, total_blocks)
        
        if props.enable_roads:
            create_road_network(
                roads_collection,
                props.city_width,
                props.city_depth,
                props.block_size,
                props.road_width
            )
        
        sidewalk_mat = create_material("SidewalkMaterial", (0.5, 0.5, 0.5), roughness=0.85)
        
        building_count = 0
        park_count = 0
        
        for bx in range(props.city_width):
            for by in range(props.city_depth):
                block_num = bx * props.city_depth + by
                bpy.context.window_manager.progress_update(block_num)
                
                block_center_x = start_x + bx * (props.block_size + props.road_width) + props.block_size / 2
                block_center_y = start_y + by * (props.block_size + props.road_width) + props.block_size / 2
                
                is_park = props.enable_parks and random.random() < props.park_probability
                
                if is_park:
                    create_park(
                        parks_collection,
                        (block_center_x, block_center_y),
                        props.block_size,
                        props.enable_trees
                    )
                    park_count += 1
                else:
                    lots_per_side = max(1, int(props.block_size / 10))
                    lot_size = props.block_size / lots_per_side
                    
                    for lx in range(lots_per_side):
                        for ly in range(lots_per_side):
                            if random.random() < props.density:
                                lot_x = block_center_x - props.block_size / 2 + lx * lot_size + lot_size / 2
                                lot_y = block_center_y - props.block_size / 2 + ly * lot_size + lot_size / 2
                                
                                building_type = get_building_type_for_district(props.district_type)
                                
                                create_building_with_base(
                                    buildings_collection,
                                    (lot_x, lot_y),
                                    lot_size,
                                    props.min_height,
                                    props.max_height,
                                    building_type,
                                    props.building_variation,
                                    props.color_variation
                                )
                                building_count += 1
                
                if props.enable_sidewalks:
                    sw_size = props.block_size + props.road_width * 0.3
                    create_sidewalk(props_collection, (block_center_x, block_center_y), (sw_size, sw_size), sidewalk_mat)
                
                if props.enable_street_lights:
                    if bx == 0 or random.random() < 0.3:
                        light_x = block_center_x - props.block_size / 2 - props.road_width / 2
                        create_street_light(lights_collection, (light_x, block_center_y))
                    if by == 0 or random.random() < 0.3:
                        light_y = block_center_y - props.block_size / 2 - props.road_width / 2
                        create_street_light(lights_collection, (block_center_x, light_y))
        
        bpy.context.window_manager.progress_end()
        
        if props.enable_ground:
            create_ground(roads_collection, total_width, total_depth)
        
        if props.enable_lighting:
            create_scene_lighting(lights_collection)
        
        bpy.ops.view3d.view_all(center=True)
        
        self.report({'INFO'}, f"City generated! {building_count} buildings, {park_count} parks. Seed: {seed}")
        return {'FINISHED'}


class CITYGEN_OT_clear(Operator):
    bl_idname = "citygen.clear"
    bl_label = "Clear City"
    bl_description = "Remove all city objects from the scene"
    bl_options = {'REGISTER', 'UNDO'}
    
    def execute(self, context):
        clear_city()
        self.report({'INFO'}, "City cleared!")
        return {'FINISHED'}


class CITYGEN_OT_randomize_seed(Operator):
    bl_idname = "citygen.randomize_seed"
    bl_label = "Randomize"
    bl_description = "Generate a new random seed"
    bl_options = {'REGISTER', 'UNDO'}
    
    def execute(self, context):
        context.scene.city_generator.seed = random.randint(0, 999999)
        return {'FINISHED'}


class CITYGEN_PT_main_panel(Panel):
    bl_label = "Procedural City Generator Pro"
    bl_idname = "CITYGEN_PT_main_panel"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = 'City Generator'
    
    def draw(self, context):
        layout = self.layout
        props = context.scene.city_generator
        
        box = layout.box()
        box.label(text="Quick Preset", icon='PRESET')
        row = box.row(align=True)
        row.prop(props, "preset", text="")
        row.operator("citygen.apply_preset", text="", icon='CHECKMARK')


class CITYGEN_PT_dimensions_panel(Panel):
    bl_label = "City Dimensions"
    bl_idname = "CITYGEN_PT_dimensions_panel"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = 'City Generator'
    bl_parent_id = "CITYGEN_PT_main_panel"
    bl_options = {'DEFAULT_CLOSED'}
    
    def draw(self, context):
        layout = self.layout
        props = context.scene.city_generator
        
        layout.prop(props, "city_width")
        layout.prop(props, "city_depth")
        layout.prop(props, "block_size")
        layout.prop(props, "road_width")


class CITYGEN_PT_buildings_panel(Panel):
    bl_label = "Building Settings"
    bl_idname = "CITYGEN_PT_buildings_panel"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = 'City Generator'
    bl_parent_id = "CITYGEN_PT_main_panel"
    bl_options = {'DEFAULT_CLOSED'}
    
    def draw(self, context):
        layout = self.layout
        props = context.scene.city_generator
        
        layout.prop(props, "district_type")
        layout.prop(props, "density", slider=True)
        layout.prop(props, "min_height")
        layout.prop(props, "max_height")
        layout.prop(props, "building_variation", slider=True)
        layout.prop(props, "color_variation", slider=True)


class CITYGEN_PT_features_panel(Panel):
    bl_label = "City Features"
    bl_idname = "CITYGEN_PT_features_panel"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = 'City Generator'
    bl_parent_id = "CITYGEN_PT_main_panel"
    bl_options = {'DEFAULT_CLOSED'}
    
    def draw(self, context):
        layout = self.layout
        props = context.scene.city_generator
        
        col = layout.column(align=True)
        col.prop(props, "enable_roads")
        col.prop(props, "enable_sidewalks")
        col.prop(props, "enable_ground")
        col.prop(props, "enable_lighting")
        
        layout.separator()
        
        col = layout.column(align=True)
        col.prop(props, "enable_parks")
        if props.enable_parks:
            col.prop(props, "park_probability", slider=True)
            col.prop(props, "enable_trees")
        
        layout.separator()
        layout.prop(props, "enable_street_lights")


class CITYGEN_PT_seed_panel(Panel):
    bl_label = "Random Seed"
    bl_idname = "CITYGEN_PT_seed_panel"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = 'City Generator'
    bl_parent_id = "CITYGEN_PT_main_panel"
    bl_options = {'DEFAULT_CLOSED'}
    
    def draw(self, context):
        layout = self.layout
        props = context.scene.city_generator
        
        layout.prop(props, "use_random_seed")
        
        if not props.use_random_seed:
            row = layout.row(align=True)
            row.prop(props, "seed")
            row.operator("citygen.randomize_seed", text="", icon='FILE_REFRESH')


class CITYGEN_PT_actions_panel(Panel):
    bl_label = "Actions"
    bl_idname = "CITYGEN_PT_actions_panel"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = 'City Generator'
    bl_parent_id = "CITYGEN_PT_main_panel"
    
    def draw(self, context):
        layout = self.layout
        
        row = layout.row(align=True)
        row.scale_y = 2.0
        row.operator("citygen.generate", icon='PLAY')
        
        layout.separator()
        
        row = layout.row(align=True)
        row.scale_y = 1.3
        row.operator("citygen.clear", icon='TRASH')


classes = (
    CityGeneratorProperties,
    CITYGEN_OT_apply_preset,
    CITYGEN_OT_generate,
    CITYGEN_OT_clear,
    CITYGEN_OT_randomize_seed,
    CITYGEN_PT_main_panel,
    CITYGEN_PT_dimensions_panel,
    CITYGEN_PT_buildings_panel,
    CITYGEN_PT_features_panel,
    CITYGEN_PT_seed_panel,
    CITYGEN_PT_actions_panel,
)


def register():
    for cls in classes:
        bpy.utils.register_class(cls)
    bpy.types.Scene.city_generator = bpy.props.PointerProperty(type=CityGeneratorProperties)
    print("Procedural City Generator Pro v2.0 registered.")


def unregister():
    for cls in reversed(classes):
        bpy.utils.unregister_class(cls)
    del bpy.types.Scene.city_generator
    print("Procedural City Generator Pro unregistered.")


if __name__ == "__main__":
    register()
