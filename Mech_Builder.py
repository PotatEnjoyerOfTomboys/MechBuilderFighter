from copy import deepcopy

import pygame as pg
import os
import math
import time

# ----------------------------------------------------------------------------------------------------------------------
# Manufacturer OS part compatibility
# ----------------------------------------------------------------------------------------------------------------------
#                                           -------|-------|-------|-------|-------|-------|-------|-------|
#   Manufacturer                OS          SWM     Socrate Toolkit Nest    EW      LR      spe     FMB
#   Steel Wing Metalworks       DiamondOS   High    Low     Mid     Low     Mid     Mid     Mid     Mid     LMH 251
#   Socrates                    Plato       Low     High    Mid     Low     High    Mid     Low     Low     LMH 422
#   Toolkit Manufacturing       Lx OS       Mid     Low     High    Mid     Low     Mid     Mid     Mid     LMH 251
#   Nest                        <>          Low     Low     Mid     High    Low     Low     Low     Mid     LMH 521
#   <Electronic warfare>        <>          Mid     Mid     Low     Low     High    Mid     High    Low     LMH 332
#   <Long range>                Arda        Mid     Mid     Mid     Low     Low     High    Low     Mid     LMH 341
#   Special                     Saucisson   Mid     Mid     Low     Low     Mid     Low     High    Low     LMH 431
#                               Soulless    Low     Low     Low     Low     Low     Low     High    High    LMH 602
#   FMB                         <>          Low     Low     Mid     Mid     Low     Low     Low     High    LMH 521
#                                           LMH 441 LMH 531 LMH 351 LMH 621 LMH 522 LMH 441 LMH 423 LMH 342

# ----------------------------------------------------------------------------------------------------------------------
# Drivers
# ----------------------------------------------------------------------------------------------------------------------
# Name                          Manu.       Cost    Effect
#   Compatibility               *           High.   Raise OS with manufacturer compatibility level of the driver by 1
#                                                     Can't go over High (3)
#   Energy Weapons              Socrates    Mid.    Energy weapons made by Socrates act as they have max compatibility
#   Torso Mounted Guns          FMB         Mid.    Torso-guns mounted on FMB parts can be used regardless of
#                                                     compatibility. Will act as if compatibility is at Medium (2).
#   Universal Ring Torso Driver FSC         Low.    All ring torso can rotate regardless of compatibility.
#   Improved Recoil Controller              Mid.    Reduces recoil.
#   Energy Weapon Overclock                 Low.    Energy weapons deal more damage but have less ammo.
#   Energy Weapon ?????????                 Low.    Energy weapons have a faster recharge rate.

# ----------------------------------------------------------------------------------------------------------------------
# Parts stat info
# ----------------------------------------------------------------------------------------------------------------------
# Universal
#   Weight                  How much weight the part has
#   E Cost                  How much it takes from the Gen Supply
#   H Cost                  Reduces cooling. If the cooling gets too low. You'll overheat
#   P Cost                  How much it uses from the Computer's Process. Power
#   Manu. Compatibility     Affect how well parts perform with the OS

# Frame and Weapons
#   Balance                 Offset that gets applied to the center of the MA, makes it lean in the direction of movement
#                               or stumble if high, and it goes too fast
#   H Capacity              How much heat the part can store before causing issues


# Frame
#   General
#       Armour points       How much health the piece adds to the MA
#       Ke def              Damage reduction for Kinetic damage
#       Bl def              Damage reduction for Blast damage
#       En def              Damage reduction for Energy damage
#       Camera              If it has cameras or not and it's quality, affects targeting range
#       Firing Stability    Affects the rate it takes for a weapon to go back to where you're aiming
#   Head
#       Radar range         Area covered by the radar signal, used by missiles. Used for mini map
#       Radar refresh       Rate at which radar signal is sent, used by missiles. Used for mini map
#       H Sensor            Detects heat.
#       R Sensor            Detects other radar signals.
#       ECM def             Reduces ECM effects
#   Torso
#       Gen Efficacy        Modifier to Gen Output and Gen Supply
#       Rad Efficacy        Modifier to H Capacity and Cooling rate
#       Bst Efficacy        Modifier to Boost Accel and Boost E cost
#       Stability           Affects the threshold of stumbling
#       Torso Feature       Special feature unique to the Torso. Require Mid compatibility
#   Arm (Left, Right)
#       Arm Weight Cap      How much weight this arm can hold
#       Handling            How quick the arms can move weapons
#       Recoil Control      How much recoil the arms are able to absorb. If too low some weapons can't be shot.
#       Aim Mod             How much spread is reduced by the arm
#       Melee Ability       .
#   Leg
#       Weight Cap          How much weight the whole MA can hold
#       Turn rate           How quickly the MA turns
#       Walk speed          Top speed of MA in walk mode, adjusted with total weight
#       Walk accel          Rate at which speed is gained in walk mode, adjusted with total weight
#       Stability           Affects the threshold of stumbling
#       Hover Efficiency    % mod to the booster's hover speed

# Internals
#   Computer/FCS
#       Process. Power      How much P Cost the whole MA can take. Excess decreases the Boot Up time
#       Memory Supply       How much drivers can be installed on the MA
#       Target Acq. Spd.    How fast the MA can lock onto a target
#       Targeting Range     Limit on how far a target can be locked on
#       M. Target Acq. Spd. How fast the MA can lock onto a target for missiles
#       M. Targeting Range  Limit on how far a target can be locked on for missiles
#       M. Target Count     Limit on how many targets can be locked on for missiles
#       Power-On time       Affects how long the start-up sequence lasts
#       ECM def             Reduces ECM effects
#   OS
#       Malfunction rate    How often the computer might crash. Compatibility is HEAVILY affecting this
#       Features            Special effects the OS gives to the MA. Helpful for weapons.
#       Boot Up time        Affects how long the start-up sequence lasts
#   Generator
#       Gen Output          How much energy is generated
#       Gen Capacity        How much energy the generator can hold
#       Gen Supply          How much E Cost the whole MA can take
#       H Warning Zone      If heat over that threshold, Gen Output is reduced
#       Restart time        Affects how long the start-up sequence lasts
#       Energy Wpn. Eff.    Modifier to the energy cost of laser weapons
#       ECM def             Reduces ECM effects
#   Radiator
#       H Capacity          How much heat the MA can take before having to make an emergency shutdown
#       Cooling rate        How much heat is lost constantly
#       Heat transfer rate  How fast heat is transferred from the mech to the radiator
#       Energy efficiency   how much energy it takes to remove 1 point of heat
#       Flow control        how mich the cooling rate can vary to reduce energy consumption based on heat (higher means less energy used when heat is low)
#   Boosters
#       Hover speed         Top speed of MA in hover mode, adjusted with total weight
#       Boost Accel         Rate at which speed is gained in hover and boost mode, adjusted with total weight
#       Boost E cost        How much energy is drained when boosting
#       Boost H cost        How much heat is added when boosting
#       Melee boost         How far melee lunges can send the MA forward, affected by the weapon
#       Hover opt cap       If this number is exceeded, hovering will cause the mech to start overheating

# ----------------------------------------------------------------------------------------------------------------------
# Weapons
# ----------------------------------------------------------------------------------------------------------------------
# Gen
#       Dmg Type            Which damage type it uses (Ke, Bl, En)
#       Weapon type         Which weapon type it is
#                               Gun         Rifle, Machine Gun, Sniper, Shotgun, Gatling, Handgun. Railgun, Cannon,
#                               Explosive   Missile L., Rocket L., Grenade L.
#                               Misc.       Blade, Flamethrower, Battery, Radar, Storage, Cooler, ECM, Shield, Drone
#       Damage amount       How much damage is dealt. If any
#       Heat increase       How much heat is added when using the weapon
#       Fire rate           How fast it takes for the weapon to do its stuff.
#       Accuracy
#       Magazine size
#       Ammo pool
#       Recoil
# Gun
#   General                 (Rifle, Machine Gun, Sniper, Handgun, Cannon)
#   Shotgun
#       Pellet count        How many pellets is shot by the shotgun
#   Gatling
#       Heat up rate        Rate at which the gatling heats up and stop firing. (unrelated to the mech heat)
#   Railgun
#       Charge up rate      .
# Explosive
#   General                 (Rocket L., Grenade L.)
#       Explosion radius    How big the explosion is.
#   Missile L.
#       Manoeuvrability     How fast the missile can change its heading
#       Missile type        Add extra behaviours to the missile.
#                               Basic,      just projectile that track their target
#                               Proximity   explodes before hitting the target, better hit chances
#                               Scatter
#                               Siege       stays in place before boosting toward the target
# Misc.
#   Blade
#   Flamethrower
#       Output Temperature  The rate at which it increases the heat of the target
#   Battery (only one model)
#   Radar
#       Radar range         Area covered by the radar signal, used by missiles. Used for mini map
#       Radar refresh       Rate at which radar signal is sent, used by missiles. Used for mini map
#       H Sensor            Detects heat.
#       R Sensor            Detects other radar signals.
#       ECM def             Reduces ECM effects
#   Storage (only one model)
#   Cooler (only one model)
#   ECM
#   Shield
#   Drone

# ----------------------------------------------------------------------------------------------------------------------
# Parts list
# Head
#       Weight,  E Cost,  H Cost,  H Capacity,  P Cost,  Balance, Compatibility     Affect how well parts perform with the OS
# #       Armour points       How much health the piece adds to the MA
# #       Ke def              Damage reduction for Kinetic damage
# #       Bl def              Damage reduction for Blast damage
# #       En def              Damage reduction for Energy damage
# #       Camera              If it has cameras or not and it's quality, affects targeting range
# #       Firing Stability    Affects the rate it takes for a weapon to go back to where you're aiming
# #   Head
# #       Radar range         Area covered by the radar signal, used by missiles. Used for mini map
# #       Radar refresh       Rate at which radar signal is sent, used by missiles. Used for mini map
# #       H Sensor            Detects heat.
# #       R Sensor            Detects other radar signals.
# #       ECM def             Reduces ECM effects
# Torso
# Arm
# Leg

# Computer
# OS
# Generator
# Radiator
# Booster

#



# ----------------------------------------------------------------------------------------------------------------------
# Mission
# ----------------------------------------------------------------------------------------------------------------------
#   1A  2A  3A  4A  5A  6A  Loyalty (Stay with the colony, Fight Bloodhound)
#       2B  3B  4B  5B  6B  The Nest  (Follow Raven)
#           3C  4C  5C  6C  Free Actor (Escape by yourself)
#               4D  5D  6D  (Chased by Venator-Custos)
#                   5E      Escape (Follow Valais)
#                   5F  6F  Destruction (Follow Geneva)
#   21 missions

# 1A    Caster 6 is tasked with protecting the Colony
#   Defend Colony       2A
#   Attack Colony       2B
# 2A
#   .                   3A
#   .                   3B
# 3A
#   .                   4A
#   .                   4B
# 4A
#   .                   5A
#   .                   5B
# 5A    Caster 6 is sent to clear out a highway in preparation for the final offensive
#   Time limit, destroy enough things within it to keep going on A path
#   .                   6A
#   .                   6B
# 6A    Caster 6 must destroy the main supply depot to end the conflict
#   Destroy Depot       Ending A: Loyalty, Caster 6 becomes a feared mercenary


# 2B
#   .                   3B
#   .                   3C
# 3B
#   .                   4B
#   .                   4C
# 4B    Caster 6 is deployed in a major chaotic battle
#   Complete Objective          5B
#   Abandon the unit            5C
# 5B
#   Complete Objective          6B
# 6B    Raven challenges Caster 6 to a duel to test out the Orion prototype
#   Defeat Raven                Ending B: The Nest, Caster 6 joins the Nest


# 3C
#   .                   4B
#   .                   4C
#   .                   4D
# 4C
#   .                   5C
#   .                   5D
#   .                   5E
# 5C
#   Evade Anti-Deserter Unit    6C
# 6C
#   Defeat Elevator defenses    Ending C: Free Actor,


# 4D    Caster 6 is in the same area as Valais' bandits while bounty hunters go after them.
#   Work Alone                  5D
#   Follow Valais               5E
#   Follow Geneva               5F
# 5D
# 6D
#   Beat Venator-Custos         Ending D:


# 5E
#   Reach Space elevator        Ending E: Escape, Caster 6 along the rest of the pirates dies


# 5F
#   Destroy Settlement          6F
# 6F
#   Beat Valais, Bloodhound
#   Raven & Venator-Custos      Ending F: Destruction, Caster 6 becomes "The Biggest Monster known to the world"


# 3 special mobile armour
#   Crippled Laddie.    4-leg fire support, all frame parts are modified regular parts
#   ?                   "Super robot"
#   Frisch              Toolkit manufacturing Forbes variant

pg.init()

# import Fun
pg.display.set_mode((500, 296))

MAX_MECH_HEIGHT = 96
HEIGHT_DIFF = 0.7
pos = [100, 125]

mech_surf_size = 112 # Making sure this number is as small as possible helps a lot with performances
mech_surf_size_halved = mech_surf_size // 2
empty_mech_surf = pg.Surface((mech_surf_size, mech_surf_size))

empty_mech_surf_copy = pg.Surface((mech_surf_size, mech_surf_size))
empty_mech_surf_copy.fill((0, 0, 0))
empty_mech_surf_copy.fill((0, 0, 0, 0))
empty_mech_surf.set_colorkey((0, 0, 0))
empty_mech_surf_copy.blit(empty_mech_surf, (0, 0))
empty_mech_surf = empty_mech_surf_copy
empty_mech_surf.set_colorkey((0, 0, 0))
empty_mech_surf.convert_alpha()


def get_image(img):
    return pg.image.load(os.path.join(img)).convert_alpha()


FONT_NAME = ["Sprites/JetBrainsMono-SemiBold.ttf"]
get_font = lambda a, b :  pg.font.SysFont(a, b)
FONTS = {"big": get_font(FONT_NAME[0], 50),
         "med": get_font(FONT_NAME[0], 25),
         "fuk": get_font(FONT_NAME[0], 20),
         "sma": get_font(FONT_NAME[0], 15),
         "dia": get_font(FONT_NAME[0], 30)}
UI_FONT = get_font(FONT_NAME[0], 18)

def write_text(WIN, font, text, colour, pos, scrolling):
    WIN.blit(FONTS[font].render(text, True, colour), [pos[0] + scrolling[0], pos[1] + scrolling[1]])


def swap(swap_img, old_colour, new_colour):
    # To swap with and have transparency
    # place (0, 0, 0) at the end of old_colour and (0, 0, 0, 0) at the end of new_colour
    # sawp_img should not have transparency

    # Based on DaFluffyPotato code
    # Changes : the 2 function have been fused, the function is more flexible with inputs
    for colour_swap in range(len(old_colour)):
        img_copy = pg.Surface(swap_img.get_size())
        img_copy.fill((0, 0, 0))
        img_copy.fill(new_colour[colour_swap])
        swap_img.set_colorkey(old_colour[colour_swap])
        img_copy.blit(swap_img, (0, 0))
        swap_img = img_copy
    swap_img.set_colorkey((0, 0, 0))
    return swap_img


def num_between(p1, p2):
    if p1 < p2:
        return p2 - p1
    return p1 - p2


def distance_between(p1, p2):
    return math.hypot(p2[0] - p1[0], p2[1] - p1[1])


def angle_between(p1, p2):
    return math.degrees(math.atan2(p2[1] - p1[1], p2[0] - p1[0]))


def move_with_vel_angle(base_pos, vel, angle):
    # I could switch math.pi to 3
    angle = angle * math.pi / 180
    # return [base_pos[0] - vel * math.sin(angle), base_pos[1] - vel * math.cos(angle)]  # Evil
    return [base_pos[0] - vel * math.cos(angle), base_pos[1] - vel * math.sin(angle)]


def timeme(method):
    # Keep this for testing, use it as a decorator
    def wrapper(*args, **kw):
        startTime = int(time.time_ns())
        # startTime = datetime.datetime.now().microsecond / 1000
        result = method(*args, **kw)
        endTime = int(time.time_ns())
        # endTime = datetime.datetime.now().microsecond / 1000
        print(endTime - startTime)
        return result

    return wrapper


def get_off_set_points(parent_img, current_img, colour, check_for_right=True):
    x, y, z = 0, 0, 0

    supa_break = False
    for p_z, s in enumerate(parent_img):
        s_copy = pg.Surface((mech_surf_size, mech_surf_size))
        s_copy.blit(s, [mech_surf_size//2-s.get_width() // 2, mech_surf_size//2-s.get_height() // 2])

        for p_x in range(s_copy.get_width()):
            for p_y in range(s_copy.get_height()):
                if s_copy.get_at((p_x, p_y)) == colour:
                    # w = 64 - s_copy.get_height() // 2
                    w = mech_surf_size//2
                    # w = 32
                    x, y, z = p_x - w, p_y - w, p_z

                    # add option to find left one instead
                    if check_for_right:
                        supa_break = True
                        break
            if supa_break: break
        if supa_break: break

    for p_z, s in enumerate(current_img):
        s_copy = s
        for p_x in range(s_copy.get_width()):
            for p_y in range(s_copy.get_height()):
                if s_copy.get_at((p_x, p_y)) == colour:
                    z = z - p_z
                    # w = 0
                    # w = 64
                    # w = 32
                    x -= s.get_width() // 2 * -1 + p_x
                    y -= s.get_height() // 2 * -1 + p_y
                    # x, y, z = x + p_x - w, y + p_y - w, z
                    return [x, y, z]
    #                 w = ((65 - s.get_height())//2)
    #                 return [(x - p_x - w), (y - p_y - w), z - p_z]
                    # return [p_x - x//2, p_y - y//2, z - p_z]

    return [x, y, z]


def get_origin_point(current_img, colour, check_for_right=True):
    x, y = 0, 0
    supa_break = False
    for p_z, s in enumerate(current_img):
        s_copy = s
        for p_x in range(s_copy.get_width()):
            for p_y in range(s_copy.get_height()):
                if s_copy.get_at((p_x, p_y)) == colour:
                    x -= s.get_width() // 2 * -1 + p_x
                    y -= s.get_height() // 2 * -1 + p_y
                    if check_for_right:
                        supa_break = True
                        break
                    return [x, y]
            if supa_break: break
        if supa_break: break

    return [x, y]


def paint(paint_mech, new_colours):
    for part in paint_mech:
        new_layers = []
        for sprite_layer in paint_mech[part]["Sprite"]:
            new_layers.append(
                swap(sprite_layer,
                 [(0, 0, 0), MECH_COL_1, MECH_COL_2, MECH_COL_3, MECH_ACCENT, MECH_LIGHT],
                 [(0, 0, 0, 0), new_colours[0], new_colours[1], new_colours[2], new_colours[3], new_colours[4]])
            )
        paint_mech[part]["Sprite"] = new_layers
    return paint_mech


def paint_single_part(paint_mech, part_id, copied_mech):
    new_layers = []
    new_colours = paint_mech[part_id]["palette"]
    for sprite_layer in copied_mech[part_id]["Sprite"]:
        new_layers.append(
            swap(sprite_layer.copy(),
                 [(0, 0, 0), MECH_COL_1, MECH_COL_2, MECH_COL_3, MECH_ACCENT, MECH_LIGHT, (255, 0, 0), (255, 0, 255), (0, 255, 0), (0, 255, 0), (0, 255, 255), (0, 255, 255), (255, 255, 0)],
                 [(0, 0, 0, 0), new_colours[0], new_colours[1], new_colours[2], new_colours[3], new_colours[4], (0, 0, 0, 0), (0, 0, 0, 0), (0, 0, 0, 0), (0, 0, 0, 0), (0, 0, 0, 0), (0, 0, 0, 0), (0, 0, 0, 0)])
        )
    paint_mech[part_id]["Sprite"] = new_layers
    if copied_mech[part_id]["Animation"]:
        all_animation = []
        for animation_frame in copied_mech[part_id]["Animation"]:
            empty_frame = []
            for animation_layer in animation_frame:
                empty_frame.append(
                    swap(animation_layer.copy(),
                         [(0, 0, 0), MECH_COL_1, MECH_COL_2, MECH_COL_3, MECH_ACCENT, MECH_LIGHT, (255, 0, 0), (255, 0, 255), (0, 255, 0), (0, 255, 0), (0, 255, 255), (0, 255, 255), (255, 255, 0)],
                         [(0, 0, 0, 0), new_colours[0], new_colours[1], new_colours[2], new_colours[3], new_colours[4], (0, 0, 0, 0), (0, 0, 0, 0), (0, 0, 0, 0), (0, 0, 0, 0), (0, 0, 0, 0), (0, 0, 0, 0), (0, 0, 0, 0)])
                )
                # (255, 0, 0), (255, 0, 255), (0, 255, 0), (0, 255, 0), (0, 255, 255), (0, 255, 255), (255, 255, 0)
                # (0, 0, 0, 0), (0, 0, 0, 0), (0, 0, 0, 0), (0, 0, 0, 0), (0, 0, 0, 0), (0, 0, 0, 0), (0, 0, 0, 0)
            all_animation.append(empty_frame.copy())
        paint_mech[part_id]["Animation"] = all_animation

    return paint_mech


def invert_sprite_stack(sprite_stack, height):
    return [pg.transform.flip(e, True, False) for e in get_sprite_stack_list(get_image(sprite_stack), height)]


def desheetator_mech_part(sprite_sheet, width):
    height = sprite_sheet.get_height()
    stand_still = sprite_sheet.subsurface((0, 0, width, height))
    animation = []
    for x in range((sprite_sheet.get_width()-width)//width):
        animation.append(sprite_sheet.subsurface((width + width * x, 0, width, height)))
    return stand_still, animation


def make_part_sub(unbuilt_mech, sprite_list, p, origin, colour, owner="Torso", check_for_right=True, p3=False):
    aaaa = [0, 0, 0]
    if p3:
        aaaa = get_off_set_points(unbuilt_mech["Torso"]["Sprite"], unbuilt_mech[owner]["Sprite"], (0, 255, 0),
                                check_for_right=check_for_right)
    p4 = get_off_set_points(unbuilt_mech[owner]["Sprite"], sprite_list, colour, check_for_right=check_for_right)

    offset = [p4[0] + p[0] + aaaa[0],
              p4[1] + p[1] + aaaa[1],
              p4[2] + p[2] + aaaa[2]]

    # offset = [p4[0]+p[0], p4[1]+p[1], p4[2] + p[2]]
    o_x, o_y = get_origin_point(sprite_list, colour)
    origin[0] -= o_x
    origin[1] -= o_y
    offset[0] -= o_x
    offset[1] -= o_y
    return origin, offset


def make_part(sprite_list, part_palette, part_type, unbuilt_mech, name, animation):
    offset = [0, 0, 0]
    p = [0, 0, 0]
    origin = [sprite_list[0].get_width() // 2, sprite_list[0].get_height() // 2]

    owner = "Leg"
    if part_type == "Torso":
        offset = get_off_set_points(unbuilt_mech["Leg"]["Sprite"], sprite_list, (255, 0, 0))
        owner = "Leg"
        o_x, o_y = get_origin_point(sprite_list, (255, 0, 0))
        origin[0] -= o_x
        origin[1] -= o_y
        offset[0] -= o_x
        offset[1] -= o_y

    # (255, 0, 0), (255, 0, 255), (0, 255, 0), (0, 255, 0), (0, 255, 255), (0, 255, 255), (255, 255, 0)
    # There to simplify code
    if part_type not in ["Torso", "Leg"]:
        p = get_off_set_points(unbuilt_mech["Leg"]["Sprite"], unbuilt_mech["Torso"]["Sprite"], (255, 0, 0))
        owner = "Torso"

    # Get real offset
    if part_type in ["Head", "Arm L", "Arm R", "Shoulder R", "Shoulder L"]:
        origin, offset = make_part_sub(unbuilt_mech, sprite_list, p, origin,
                                       {"Head": (255, 0, 255),
                                        "Arm L": (0, 255, 0),
                                        "Arm R": (0, 255, 0),
                                        "Shoulder R": (0, 255, 255),
                                        "Shoulder L": (0, 255, 255)
                                        }[part_type],
                                       check_for_right=part_type in ["Arm R", "Shoulder R"])

    if part_type == "Arm Shoulder R":
        p4 = get_off_set_points(unbuilt_mech["Torso"]["Sprite"], unbuilt_mech["Arm R"]["Sprite"], (0, 255, 0), check_for_right=True)
        p5 = get_off_set_points(unbuilt_mech["Arm R"]["Sprite"], sprite_list, (0, 255, 255))
        offset = [p5[0]+p4[0], p5[1]+p4[1], p5[2] + p[2] + p4[2]]
        owner = "Arm R"
    if part_type == "Arm Shoulder L":
        p4 = get_off_set_points(unbuilt_mech["Torso"]["Sprite"], unbuilt_mech["Arm L"]["Sprite"], (0, 255, 0), check_for_right=False)
        p6 = get_off_set_points(unbuilt_mech["Arm L"]["Sprite"], sprite_list, (0, 255, 255))
        offset = [p6[0]+p4[0]+p[0], p6[1]+p4[1]+p[1], p6[2] + p[2] + p4[2]]
        owner = "Arm L"
    if part_type in ["Wpn L", "Wpn R"]:
        # p4 = get_off_set_points(unbuilt_mech["Torso"]["Sprite"], unbuilt_mech["Arm L"]["Sprite"], (0, 255, 0), check_for_right=False)
        # p7 = get_off_set_points(unbuilt_mech["Arm L"]["Sprite"], sprite_list, (255, 255, 0))
        # offset = [p7[0]+p4[0]+p[0], p7[1]+p4[1]+p[1], p7[2] + p[2] + p4[2]]
        # owner = "Arm L"
    # if part_type == "Wpn R":
        owner = f"Arm {part_type[-1]}"
        origin, offset = make_part_sub(unbuilt_mech, sprite_list, p, origin,
                                       (255, 255, 0), owner=owner,
                                       check_for_right=part_type == "Wpn R", p3=True)
        # p3 = get_off_set_points(unbuilt_mech["Torso"]["Sprite"], unbuilt_mech["Arm R"]["Sprite"], (0, 255, 0), check_for_right=True)
        # p7 = get_off_set_points(unbuilt_mech["Arm R"]["Sprite"], sprite_list, (255, 255, 0))
        # offset = [p7[0]+p3[0]+p[0], p7[1]+p3[1]+p[1], p7[2] + p[2] + p3[2]]

    # offset distance
    offset_dist = 0
    if part_type != "Leg":
        offset_dist = abs(distance_between(unbuilt_mech[owner]["offset"], offset))

    return {"Sprite": sprite_list, "palette": part_palette.copy(),
            "Animation": animation, "Animation state": -1, "Draw angle": 0,
            "stack layers": len(sprite_list), "origin": origin, "offset": offset, "offset dist": offset_dist,
            "origin copy": origin.copy(), "offset copy": offset.copy(),
            "Type": part_type, "Owner": owner, "Child": [], "Name": name}


def blit_rotate(surf, image, pos, origin_pos, angle):
    # This is used to draw weapons
    # offset from pivot to center
    image_rect = image.get_rect(topleft=(pos[0] - origin_pos[0], pos[1] - origin_pos[1]))
    offset_center_to_pivot = pg.math.Vector2(pos) - image_rect.center

    # roatated offset from pivot to center
    rotated_offset = offset_center_to_pivot.rotate(-angle)

    # rotated image center
    rotated_image_center = (pos[0] - rotated_offset.x, pos[1] - rotated_offset.y)

    # get a rotated image
    rotated_image = pg.transform.rotate(image, angle)
    rotated_image_rect = rotated_image.get_rect(center=rotated_image_center)

    # rotate and blit the image
    surf.blit(rotated_image, rotated_image_rect)


class Mech:
    def __init__(self, mech_parts, mech_palette, name, pos):
        self.name = name
        self.time = 0
        # This class is used to render mechs which have individual parts
        self.mech_parts = {}
        self.mech_palette = mech_palette
        for part_to_add in mech_parts:
            animation = False
            if "Animation" in part_to_add:
                animation = part_to_add["Animation"]
            self.mech_parts.update(
                {part_to_add["Type"]: make_part(part_to_add["Sprite"], self.mech_palette[part_to_add["Type"]], part_to_add["Type"], self.mech_parts, part_to_add["Name"], animation=animation)})
        for p in self.mech_parts:
            if self.mech_parts[p]["Owner"]:
                self.mech_parts[self.mech_parts[p]["Owner"]]["Child"].append(p)


        self.backup_mech_copy = deepcopy(self.mech_parts)
        for e in self.mech_parts:
            self.mech_parts = paint_single_part(self.mech_parts.copy(), e, self.backup_mech_copy .copy())
        self.backup_mech_copy = deepcopy(self.mech_parts)

        self.mech_sprite_stack = []
        for i in range(MAX_MECH_HEIGHT):
            new_layer = []
            for e in self.mech_parts:
                if self.mech_parts[e]["offset"][2] <= i < self.mech_parts[e]["offset"][2] + self.mech_parts[e]["stack layers"]:
                    num = i - self.mech_parts[e]["offset"][2]
                    sprite = self.mech_parts[e]["Sprite"][num]
                    alt_animation = False
                    # This could be removed if all sprite stacks of a piece are stored together and a number is used to choose which we draw
                    if "Animation" in self.mech_parts[e]:
                        alt_animation = self.mech_parts[e]["Animation"]
                    new_layer.append([sprite, self.mech_parts[e], alt_animation])
            if new_layer:
                self.mech_sprite_stack.append(new_layer)
        self.pos = pos

        # {"Time": 0, "Angle Speed": 0}
        self.mech_animations = {
            "Leg": [],
            "Torso": [],
            "Head": [],
            "Arm L": [],
            "Arm R": [],
            "Wpn L": [],
            "Wpn R": [],
            "Arm Shoulder L": [],
            "Arm Shoulder R": [],
            "Shoulder L": [],
            "Shoulder R": [],
        }

    def animate(self):
        # Used to do animations that doesn't need different sprites

        for part in self.mech_parts:
            if self.mech_animations[part]:
                info = self.mech_animations[part][0]
                # Make animation timer go down
                info["Time"] -= 1

                # Change the main part's draw angle
                self.mech_parts[part]["Draw angle"] += info["Angle Speed"]

                for child in self.mech_parts[part]["Child"]:
                    self.mech_parts[child]["Draw angle"] += info["Angle Speed"]

                    # Modify offset here
                    n_offset = move_with_vel_angle(
                        self.mech_parts[part]["offset"],
                        self.mech_parts[child]["offset dist"],
                        angle_between(self.mech_parts[child]["offset"], self.mech_parts[part]["offset"]) - info["Angle Speed"]
                    )
                    self.mech_parts[child]["offset"] = [n_offset[0], n_offset[1], self.mech_parts[part]["offset"][2]]

                    for grand_child in self.mech_parts[child]["Child"]:
                        self.mech_parts[grand_child]["Draw angle"] += info["Angle Speed"]

                        # Modify offset here
                        n_offset = move_with_vel_angle(
                            self.mech_parts[child]["offset"], self.mech_parts[grand_child]["offset dist"],
                            angle_between(self.mech_parts[grand_child]["offset"], self.mech_parts[child]["offset"]) - info[
                                "Angle Speed"])
                        self.mech_parts[grand_child]["offset"] = [n_offset[0], n_offset[1], self.mech_parts[child]["offset"][2]]
                if info["Time"] == 0:
                    self.mech_animations[part].pop(0)

    def reset_animations(self):
        for p in self.mech_parts:
            self.mech_parts[p]["Draw angle"] = 0
            self.mech_parts[p]["origin"] = self.mech_parts[p]["origin copy"]
            self.mech_parts[p]["offset"] = self.mech_parts[p]["offset copy"]

        # self.mech_parts = deepcopy(self.backup_mech_copy)
        print("Mech reset")
        self.mech_animations = {
            "Leg": [], "Torso": [], "Head": [],
             "Arm L": [], "Arm R": [],
             "Wpn L": [], "Wpn R": [],
            "Arm Shoulder L": [], "Arm Shoulder R": [],
            "Shoulder L": [], "Shoulder R": [],
        }

    def start_animation(self, part, time, target_angle, current_angle):
        direction = [1, -1][int(target_angle > current_angle)]

        self.mech_animations[part].append({
            "Time": time,
            "Angle Speed": round(num_between(target_angle, current_angle) / time * direction, 2)
        })

    def draw(self, win, angle):
        self.animate()  # Don't know where to put that
        mech_surface = win

        height_mod = 1.3  # This can be used to optimize the render by removing some layers of the sprite stack

        for count, layer in enumerate(self.mech_sprite_stack):
            draw_height = count * height_mod
            layer_surf = empty_mech_surf.copy()
            for layer_info in layer:
                sprite = layer_info[0]
                if layer_info[1]["Animation state"] > -1:
                    sprite = layer_info[2][layer_info[1]["Animation state"]][count] # Count is a temporary measure, would fuck over parts that aren't legs

                blit_rotate(layer_surf, sprite,
                            [mech_surf_size // 2  + layer_info[1]["offset"][0],
                              mech_surf_size // 2  + layer_info[1]["offset"][1]],
                            layer_info[1]["origin"],
                            layer_info[1]["Draw angle"])

            layer_surf = pg.transform.rotate(layer_surf, angle * -1 - 90) # This part could be replaced using the animation system, might look into it
            mech_surface.blit(layer_surf,
                              (self.pos[0] - layer_surf.get_width() // 2,
                               self.pos[1] - layer_surf.get_height() // 2 - HEIGHT_DIFF * draw_height
                                * (1 + math.sin(self.time/20)*3) # Bouncy mode
                               ))
        self.time += 1


get_sprite_stack_list = lambda img, height: [img.subsurface((0, img.get_height() - height * (x + 1), img.get_width(), height)).convert_alpha() for x in range(img.get_height()//height)]

igneous_palette = [[147, 118, 123], [103, 88, 85], [78, 55, 72], [44, 39, 47], [226, 103, 38]]
MECH_COL_1 = (185, 185, 185)
MECH_COL_2 = (127, 127, 127)
MECH_COL_3 = (100, 100, 100)
MECH_ACCENT = (55, 55, 55)
MECH_LIGHT = (226, 103, 38)
DEFAULT_PALETTE = [MECH_COL_1, MECH_COL_2, MECH_COL_3, MECH_ACCENT, MECH_LIGHT]
palette = [list(MECH_COL_1), list(MECH_COL_2), list(MECH_COL_3), list(MECH_ACCENT), list(MECH_LIGHT)]

default_palette = {
    "Leg": [            MECH_COL_1, MECH_COL_2, MECH_COL_3, MECH_ACCENT, MECH_LIGHT],
    "Torso": [          MECH_COL_1, MECH_COL_2, MECH_COL_3, MECH_ACCENT, MECH_LIGHT],
    "Head": [           MECH_COL_1, MECH_COL_2, MECH_COL_3, MECH_ACCENT, MECH_LIGHT],
    "Arm L": [          MECH_COL_1, MECH_COL_2, MECH_COL_3, MECH_ACCENT, MECH_LIGHT],
    "Arm R": [          MECH_COL_1, MECH_COL_2, MECH_COL_3, MECH_ACCENT, MECH_LIGHT],
    "Wpn L": [          MECH_COL_1, MECH_COL_2, MECH_COL_3, MECH_ACCENT, MECH_LIGHT],
    "Wpn R": [          MECH_COL_1, MECH_COL_2, MECH_COL_3, MECH_ACCENT, MECH_LIGHT],
    "Shoulder L": [     MECH_COL_1, MECH_COL_2, MECH_COL_3, MECH_ACCENT, MECH_LIGHT],
    "Shoulder R": [     MECH_COL_1, MECH_COL_2, MECH_COL_3, MECH_ACCENT, MECH_LIGHT],
    "Arm Shoulder L": [ MECH_COL_1, MECH_COL_2, MECH_COL_3, MECH_ACCENT, MECH_LIGHT],
    "Arm Shoulder R": [ MECH_COL_1, MECH_COL_2, MECH_COL_3, MECH_ACCENT, MECH_LIGHT],
}
full_mech_palette = {
    "Leg": [            [90, 53, 53], [126, 74, 74], [25, 25, 25], [44, 39, 47], [226, 103, 38]],
    "Torso": [          [126, 74, 74], [90, 53, 53], [90, 53, 53], [25, 25, 25], [226, 103, 38]],
    # "Head": [           [126, 74, 74], [126, 74, 74], [90, 53, 53], [44, 39, 47], [226, 103, 38]],
    "Head": [           [74, 74, 126], [196, 196, 196], [53, 53, 90], [44, 39, 47], [226, 103, 38]],
    "Arm L": [          [147, 118, 123], [103, 88, 85], [78, 55, 72], [44, 39, 47], [226, 103, 38]],
    "Arm R": [          [147, 118, 123], [103, 88, 85], [78, 55, 72], [44, 39, 47], [226, 103, 38]],
    "Wpn L": [          [147, 118, 123], [103, 88, 85], [78, 55, 72], [44, 39, 47], [226, 103, 38]],
    "Wpn R": [          [147, 118, 123], [103, 88, 85], [78, 55, 72], [44, 39, 47], [226, 103, 38]],
    "Shoulder L": [     [147, 118, 123], [103, 88, 85], [78, 55, 72], [44, 39, 47], [226, 103, 38]],
    "Shoulder R": [     [147, 118, 123], [103, 88, 85], [78, 55, 72], [44, 39, 47], [226, 103, 38]],
    "Arm Shoulder L": [ [147, 118, 123], [103, 88, 85], [78, 55, 72], [44, 39, 47], [226, 103, 38]],
    "Arm Shoulder R": [ [147, 118, 123], [103, 88, 85], [78, 55, 72], [44, 39, 47], [226, 103, 38]],
}

bloodhound_palette = {
    "Leg": [            [83, 69, 34], [27, 27, 27], [58, 29, 29], [17, 17, 17], [226, 103, 38]],
    "Torso": [          [115, 95, 48], [81, 40, 40], [37, 37, 37], [23, 23, 23], [226, 103, 38]],
    "Head": [           [141, 117, 58], [45, 45, 45], [99, 50, 50], [29, 29, 29], [249, 113, 42]],
    "Arm L": [          [128, 106, 53], [41, 41, 41], [90, 45, 45], [26, 26, 26], [226, 103, 38]],
    "Arm R": [          [128, 106, 53], [41, 41, 41], [90, 45, 45], [26, 26, 26], [226, 103, 38]],

    "Wpn L": [          [0, 0, 0], [0, 0, 0], [0, 0, 0], [0, 0, 0], [0, 0, 0]],

    "Wpn R": [          [96, 96, 96], [48, 48, 48], [32, 32, 32], [16, 16, 16], [249, 113, 42]],
    # "Wpn R": [          [255, 0, 255], [255, 0, 255], [255, 0, 255], [255, 0, 255], [255, 0, 255]],

    "Shoulder L": [     [96, 96, 96], [48, 48, 48], [32, 32, 32], [16, 16, 16], [226, 103, 38]],
    "Shoulder R": [     [141, 117, 58], [99, 50, 50], [45, 45, 45], [29, 29, 29], [249, 113, 42]],

    "Arm Shoulder L": [ [0, 0, 0], [0, 0, 0], [0, 0, 0], [0, 0, 0], [0, 0, 0]],
    "Arm Shoulder R": [ [0, 0, 0], [0, 0, 0], [0, 0, 0], [0, 0, 0], [0, 0, 0]],
}

rigel_palette = {
    "Leg": [            [83, 69, 34], [27, 27, 27], [58, 29, 29], [17, 17, 17], [226, 103, 38]],
    "Torso": [          [120, 106, 53], [120, 106, 53], [116, 95, 67], [26, 26, 26], [226, 103, 38]],
    "Head": [           [133, 118, 59], [103, 81, 59], [116, 95, 67], [26, 26, 26], [226, 103, 38]],
    "Arm L": [          [133, 118, 59], [103, 81, 59], [116, 95, 67], [26, 26, 26], [226, 103, 38]],
    "Arm R": [          [133, 118, 59], [103, 81, 59], [116, 95, 67], [26, 26, 26], [226, 103, 38]],

    "Wpn L": [          [96, 96, 96], [48, 48, 48], [32, 32, 32], [16, 16, 16], [249, 113, 42]],

    "Wpn R": [          [96, 96, 96], [48, 48, 48], [32, 32, 32], [16, 16, 16], [249, 113, 42]],

    "Shoulder L": [     [96, 96, 96], [48, 48, 48], [32, 32, 32], [16, 16, 16], [226, 103, 38]],
    "Shoulder R": [     [141, 117, 58], [99, 50, 50], [45, 45, 45], [29, 29, 29], [249, 113, 42]],

    "Arm Shoulder L": [ [0, 0, 0], [0, 0, 0], [0, 0, 0], [0, 0, 0], [0, 0, 0]],
    "Arm Shoulder R": [ [0, 0, 0], [0, 0, 0], [0, 0, 0], [0, 0, 0], [0, 0, 0]],
}

all_mech = [
        # {"Type": "Leg", "Sprite": get_sprite_stack_list(get_image('Sprites/Mech parts/LR-Orion.png'), 26)},
        # {"Type": "Torso", "Sprite": get_sprite_stack_list(get_image('Sprites/Mech parts/TO-Orion.png'), 64)},
        # {"Type": "Head", "Sprite": get_sprite_stack_list(get_image('Sprites/Mech parts/HD-Orion.png'), 17)},
        # {"Type": "Arm L", "Sprite": invert_sprite_stack('Sprites/Mech parts/AM-Rigel.png', 10)},
        # {"Type": "Arm R", "Sprite": get_sprite_stack_list(get_image('Sprites/Mech parts/AM-Orion.png'), 27)},
        # {"Type": "Wpn R", "Sprite": get_sprite_stack_list(get_image('Sprites/Mech parts/BL-Magma.png'), 20)},
        {"Type": "Shoulder R", "Sprite": get_sprite_stack_list(get_image('Sprites/Mech parts/ML-Archean.png'), 10)},
    ]


lb_bedrock_sprite, lb_bedrock_animation = desheetator_mech_part(get_image('Sprites/Mech parts/LB-Bedrock.png'), 37)   # width 51
lb_mantle_sprite, lb_mantle_animation = desheetator_mech_part(get_image('Sprites/Mech parts/LB-Mantle.png'), 51)   # width 51
lr_lauriers_sprite, lr_lauriers_animation = desheetator_mech_part(get_image('Sprites/Mech parts/LR-Lauriers.png'), 35)   # width 51
lb_rohan_sprite, lb_rohan_animation = desheetator_mech_part(get_image('Sprites/Mech parts/LB-Rohan.png'), 31)   # width 51
lr_tmore_sprite, lr_tmore_animation = desheetator_mech_part(get_image('Sprites/Mech parts/LR-T. More.png'), 35)   # width 51

lr_orion_sprite, lr_orion_animation = desheetator_mech_part(get_image('Sprites/Mech parts/LR-Orion.png'), 35)
list_sprite_stack = lambda img, height: [get_sprite_stack_list(stack, height=height) for stack in img]
bloodhound_mech = [
        {"Type": "Leg", "Sprite": get_sprite_stack_list(lb_mantle_sprite, 34), "Animation": list_sprite_stack(lb_mantle_animation, 34)},
        {"Type": "Torso", "Sprite": get_sprite_stack_list(get_image('Sprites/Mech parts/TO-Igneous.png'), 26)},
        {"Type": "Head", "Sprite": get_sprite_stack_list(get_image('Sprites/Mech parts/HD-Igneous.png'), 12)},
        {"Type": "Arm L", "Sprite": invert_sprite_stack('Sprites/Mech parts/AW-GT-Lopolith.png', 56)},
        {"Type": "Arm R", "Sprite": get_sprite_stack_list(get_image('Sprites/Mech parts/AM-Igneous.png'), 31)},
        {"Type": "Wpn R", "Sprite": get_sprite_stack_list(get_image('Sprites/Mech parts/BL-Magma.png'), 20)},
        {"Type": "Shoulder L", "Sprite": invert_sprite_stack('Sprites/Mech parts/CA-.png', 10)},
        {"Type": "Shoulder R", "Sprite": get_sprite_stack_list(get_image('Sprites/Mech parts/ML-Hadean.png'), 15)},
    ]
rigel_mech = [
        {"Type": "Leg", "Sprite": get_sprite_stack_list(lr_orion_sprite, 38), "Animation": list_sprite_stack(lr_orion_animation, 38)},
        {"Type": "Torso", "Sprite": get_sprite_stack_list(get_image('Sprites/Mech parts/TO-Orion.png'), 64)},
        {"Type": "Head", "Sprite": get_sprite_stack_list(get_image('Sprites/Mech parts/HD-Orion.png'), 17)},
        {"Type": "Arm L", "Sprite": invert_sprite_stack('Sprites/Mech parts/AM-Rigel.png', 10)},
        # Shoulder guns have a separate thing for draw
        {"Type": "Arm R", "Sprite": get_sprite_stack_list(get_image('Sprites/Mech parts/AW-BL-Bellatrix.png'), 58)},
        # {"Type": "Arm R", "Sprite": get_sprite_stack_list(get_image('Sprites/Mech parts/AM-Igneous.png'), 31)},
    ]

# Parts

LB_BEDROCK = {"Type": "Leg", "Sprite": get_sprite_stack_list(lb_bedrock_sprite, 40), "Animation": list_sprite_stack(lb_bedrock_animation, 40), "Name": "LB-Bedrock"}
LB_MANTLE = {"Type": "Leg", "Sprite": get_sprite_stack_list(lb_mantle_sprite, 34), "Animation": list_sprite_stack(lb_mantle_animation, 34), "Name": "LB-Mantle"}
LR_T_MORE = {"Type": "Leg", "Sprite": get_sprite_stack_list(lr_tmore_sprite, 38), "Animation": list_sprite_stack(lr_tmore_animation, 38), "Name": "T. More"}
LQ_FORBES = {"Type": "Leg", "Sprite": get_sprite_stack_list(get_image('Sprites/Mech parts/LQ-Forbes.png'), 85), "Name": "LQ-Forbes"}
LT_FITCH = {"Type": "Leg", "Sprite": get_sprite_stack_list(get_image('Sprites/Mech parts/LT-Fitch.png'), 79), "Name": "LT-Fitch", "Animation": list_sprite_stack(lb_mantle_animation, 34)}

TO_SEDIMENT = {"Type": "Torso", "Sprite": get_sprite_stack_list(get_image('Sprites/Mech parts/TO-Sediment.png'), 24), "Name": "TO-Sediment"}
TO_ROHAN = {"Type": "Torso", "Sprite": get_sprite_stack_list(get_image('Sprites/Mech parts/TO-Rohan.png'), 29), "Name": "TO-Rohan"}
TO_SUPREMATIE = {"Type": "Torso", "Sprite": get_sprite_stack_list(get_image('Sprites/Mech parts/TO-Suprematie.png'), 29), "Name": "TO-Suprématie"}
TO_FITCH = {"Type": "Torso", "Sprite": get_sprite_stack_list(get_image('Sprites/Mech parts/TO-Fitch.png'), 29), "Name": "TO-Fitch"}

HD_DOS = {"Type": "Head", "Sprite": get_sprite_stack_list(get_image('Sprites/Mech parts/HD-DOS.png'), 10), "Name": "HD-DOS"}
HD_FRISCH = {"Type": "Head", "Sprite": get_sprite_stack_list(get_image('Sprites/Mech parts/HD-Frisch.png'), 13), "Name": "HD-Frisch"}

AM_BITS_L = {"Type": "Arm L", "Sprite": invert_sprite_stack('Sprites/Mech parts/AM-Bits.png', 31), "Name": "AM-Bits"}
AM_BITS_R = {"Type": "Arm R", "Sprite": get_sprite_stack_list(get_image('Sprites/Mech parts/AM-Bits.png'), 31), "Name": "AM-Bits"}
AM_KOCC_BARMA_L = {"Type": "Arm L", "Sprite": invert_sprite_stack('Sprites/Mech parts/AM-Kocc Barma.png', 31), "Name": "AM-Kocc Barma"}
AM_KOCC_BARMA_R = {"Type": "Arm R", "Sprite": get_sprite_stack_list(get_image('Sprites/Mech parts/AM-Kocc Barma.png'), 31), "Name": "AM-Kocc Barma"}
AM_KANT_L = {"Type": "Arm L", "Sprite": invert_sprite_stack('Sprites/Mech parts/AM-Kant.png', 35), "Name": "AM-Kant"}
AM_KANT_R = {"Type": "Arm R", "Sprite": get_sprite_stack_list(get_image('Sprites/Mech parts/AM-Kant.png'), 35), "Name": "AM-Kant"}

AW_CA_TEPHRA_L = {"Type": "Arm L", "Sprite": invert_sprite_stack('Sprites/Mech parts/AW-CA-Tephra.png', 36), "Name": "AW-CA-Tephra"}
AW_CA_TEPHRA_R = {"Type": "Arm R", "Sprite": get_sprite_stack_list(get_image('Sprites/Mech parts/AW-CA-Tephra.png'), 36), "Name": "AW-CA-Tephra"}

ST_ELLIOT_R = {"Type": "Shoulder R", "Sprite": get_sprite_stack_list(get_image('Sprites/Mech parts/ST-Elliot.png'), 16), "Name": "ST-Elliot"}
ST_ELLIOT_L = {"Type": "Shoulder L", "Sprite": get_sprite_stack_list(get_image('Sprites/Mech parts/ST-Elliot.png'), 16), "Name": "ST-Elliot"}

RF_MEDITATIONS_L = {"Type": "Wpn L", "Sprite": get_sprite_stack_list(get_image('Sprites/Mech parts/RF-Meditations.png'), 34), "Name": "RF-Méditations"}
RF_MEDITATIONS_R = {"Type": "Wpn R", "Sprite": get_sprite_stack_list(get_image('Sprites/Mech parts/RF-Meditations.png'), 34), "Name": "RF-Méditations"}
SD_SHIELD_R = {"Type": "Wpn R", "Sprite": get_sprite_stack_list(get_image('Sprites/Mech parts/SD-Shield.png'), 20), "Name": "SD-Shield"}

ML_MEISSA_R = {"Type": "Shoulder R", "Sprite": get_sprite_stack_list(get_image('Sprites/Mech parts/ML-Meissa.png'), 10), "Name": "ML-Meissa"}
ML_MEISSA_L = {"Type": "Shoulder R", "Sprite": invert_sprite_stack('Sprites/Mech parts/ML-Meissa.png', 10), "Name": "ML-Meissa"}

RA_ENT_R = {"Type": "Shoulder L", "Sprite": get_sprite_stack_list(get_image('Sprites/Mech parts/RA-Ent.png'), 16), "Name": "RA-Ent"}
RA_ENT_L = {"Type": "Shoulder L", "Sprite": invert_sprite_stack('Sprites/Mech parts/RA-Ent.png', 16), "Name": "RA-Ent"}

SD_XOLE_R =  {"Type": "Shoulder R", "Sprite": get_sprite_stack_list(get_image('Sprites/Mech parts/SD-Xole.png'), 16), "Name": "SD-Xolé"}
SD_XOLE_L =  {"Type": "Shoulder R", "Sprite": invert_sprite_stack('Sprites/Mech parts/SD-Xole.png', 16), "Name": "SD-Xolé"}



MG_FINGER_L = {"Type": "Wpn L", "Sprite": get_sprite_stack_list(get_image('Sprites/Mech parts/MG-Finger.png'), 14), "Name": "Finger"}
RG_RHUN_L = {"Type": "Shoulder L", "Sprite": invert_sprite_stack('Sprites/Mech parts/RG-Rhun.png', 12), "Name": "RG-Rhun"}
RG_RHUN_R = {"Type": "Shoulder R", "Sprite": get_sprite_stack_list(get_image('Sprites/Mech parts/RG-Rhun.png'), 12), "Name": "RG-Rhun"}
HD_FITZINGER = {"Type": "Head", "Sprite": get_sprite_stack_list(get_image('Sprites/Mech parts/HD-Fitzinger.png'), 9), "Name": "HD-Fitzinger"}

AM_BONE_L = {"Type": "Arm L", "Sprite": invert_sprite_stack('Sprites/Mech parts/AM-Bone.png', 31), "Name": "AM-Bone"}
AM_BONE_R = {"Type": "Arm R", "Sprite": get_sprite_stack_list(get_image('Sprites/Mech parts/AM-Bone.png'), 31), "Name": "AM-Bone"}
SG_ROTH_R = {"Type": "Wpn R", "Sprite": get_sprite_stack_list(get_image('Sprites/Mech parts/SG-Roth.png'), 36), "Name": "SG-Roth"}
BL_GOLDMAN_L = {"Type": "Wpn L", "Sprite": invert_sprite_stack('Sprites/Mech parts/BL-Goldman.png', 27), "Name": "BL-Goldman"}

RA_SOSIKA_R = {"Type": "Shoulder R", "Sprite": get_sprite_stack_list(get_image('Sprites/Mech parts/RA-Sosika.png'), 16), "Name": "RA-Sosika"}
HD_SKULL_TRUMPETER = {"Type": "Head", "Sprite": get_sprite_stack_list(get_image('Sprites/Mech parts/HD-Skull - Trumpeter Custom.png'), 20), "Name": "HD-Skull - Trumpeter Custom"}
HD_KANT = {"Type": "Head", "Sprite": get_sprite_stack_list(get_image('Sprites/Mech parts/HD-Kant.png'), 10), "Name": "HD-Kant"}
FL_CHORIZO_L = {"Type": "Wpn L", "Sprite": invert_sprite_stack('Sprites/Mech parts/FL-Chorizo.png', 36), "Name": "FL-Chorizo"}
FL_CHORIZO_R = {"Type": "Wpn R", "Sprite": get_sprite_stack_list(get_image('Sprites/Mech parts/FL-Chorizo.png'), 36), "Name": "FL-Chorizo"}
RF_MEILLEUR_R = {"Type": "Wpn R", "Sprite": get_sprite_stack_list(get_image('Sprites/Mech parts/RF-Meilleur.png'), 30), "Name": "RF-Meilleur"}
ML_TITRE_L = {"Type": "Shoulder L", "Sprite": invert_sprite_stack('Sprites/Mech parts/ML-Titre.png', 17), "Name": "ML-Titre"}
LR_LAURIERS = {"Type": "Leg", "Sprite": get_sprite_stack_list(lr_lauriers_sprite, 38), "Animation": list_sprite_stack(lr_lauriers_animation, 38), "Name": "LR-Lauriers"}
TO_BITS = {"Type": "Torso", "Sprite": get_sprite_stack_list(get_image('Sprites/Mech parts/TO-Bits.png'), 33), "Name": "TO-Bits"}
HD_LAURIERS = {"Type": "Head", "Sprite": get_sprite_stack_list(get_image('Sprites/Mech parts/HD-Lauriers.png'), 11), "Name": "HD-Lauriers"}
EW_UNIBIT_L = {"Type": "Wpn L", "Sprite": invert_sprite_stack('Sprites/Mech parts/EW-Unibit.png', 14), "Name": "EW-Unibit"}
EW_GNU_L = {"Type": "Shoulder L", "Sprite": invert_sprite_stack('Sprites/Mech parts/EW-GNU.png', 17), "Name": "EW-GNU"}
# Mechs
proxima = [
    #   Plato
    #   CM-Tzu
    #   GE
    #   RD
    #   BO
    [LR_T_MORE, TO_ROHAN, HD_DOS, AM_KANT_L, AM_KANT_R, RF_MEDITATIONS_L, SD_SHIELD_R, ML_MEISSA_R, RA_ENT_L,
    ],
    {
    "Leg": [            [164, 164, 164], [20, 20, 20], [0, 132, 132], [20, 20, 20], [30, 224, 244]],

    "Torso": [          [224, 224, 224], [30, 30, 30], [0, 164, 164], [30, 30, 30], [30, 224, 244]],

    "Head": [           [224, 224, 224], [40, 40, 40], [0, 164, 164], [40, 40, 40], [30, 224, 244]],

    "Arm L": [          [196, 196, 196], [30, 30, 30], [196, 196, 196], [30, 30, 30], [30, 224, 244]],
    "Arm R": [          [0, 164, 164], [30, 30, 30], [196, 196, 196], [30, 30, 30], [30, 224, 244]],

    "Wpn L": [          [164, 164, 164], [20, 20, 20], [0, 132, 132], [20, 20, 20], [30, 224, 244]],

    "Wpn R": [          [164, 164, 164], [20, 20, 20], [0, 132, 132], [20, 20, 20], [30, 224, 244]],

    "Shoulder L": [     [164, 164, 164], [20, 20, 20], [0, 132, 132], [20, 20, 20], [30, 224, 244]],
    "Shoulder R": [     [164, 164, 164], [20, 20, 20], [0, 132, 132], [20, 20, 20], [30, 224, 244]],

    "Arm Shoulder L": [[196, 196, 196], [32, 32, 32], [255//5*3, 215//5*3, 0], [32, 32, 32], [196, 0, 196]],
    "Arm Shoulder R": [[196, 196, 196], [255//5*3, 215//5*3, 0], [255//5*3, 215//5*3, 0], [32, 32, 32], [196, 0, 196]],
},
    "Proxima"]
trumpeter = [
    #
    #   CM-Basalt/BR-4IN
    #   GE-
    #   RD-
    #   BO-
    [LB_BEDROCK, TO_SEDIMENT, HD_SKULL_TRUMPETER, AM_BONE_L, AM_BONE_R, BL_GOLDMAN_L, SG_ROTH_R, RA_SOSIKA_R, SD_XOLE_L],
    {
    "Leg": [            [30, 30, 90], [40, 40, 50], [30, 30, 30], [70, 70, 70], [30, 224, 244]],

    "Torso": [          [35, 35, 100], [30, 30, 30], [80, 80, 80], [20, 20, 20], [30, 224, 244]],

    "Head": [           [244, 244, 255], [1, 1, 1], [212, 212, 212], [40, 40, 40], [0, 0, 255]],

    "Arm L": [          [35, 35, 100], [30, 30, 30], [80, 80, 80], [20, 20, 20], [30, 224, 244]],
    "Arm R": [          [35, 35, 100], [30, 30, 30], [80, 80, 80], [20, 20, 20], [30, 224, 244]],

    "Wpn L": DEFAULT_PALETTE,
    "Wpn R": [          [224, 176, 36], [224*0.9, 176*0.9, 36*0.9], [224*0.4, 176*0.4, 36*0.4], [30, 30, 30], [30, 224, 244]],

    "Shoulder L": DEFAULT_PALETTE,
    "Shoulder R": DEFAULT_PALETTE,

    "Arm Shoulder L": [[196, 196, 196], [32, 32, 32], [255//5*3, 215//5*3, 0], [32, 32, 32], [196, 0, 196]],
    "Arm Shoulder R": [[196, 196, 196], [255//5*3, 215//5*3, 0], [255//5*3, 215//5*3, 0], [32, 32, 32], [196, 0, 196]],
},
    "Trumpeter"]
george_w_bush = [
    #
    #   CM-
    #   GE-
    #   RD-
    #   BO-
    [
        LB_MANTLE, TO_SUPREMATIE, HD_KANT, AM_BITS_L, AM_BITS_R, FL_CHORIZO_L, RF_MEILLEUR_R, RG_RHUN_R, ML_TITRE_L,
    ],
    {
    "Leg": [            [179, 10, 36], [244, 244, 255], [179, 10, 36], [30, 30, 30], [30, 224, 244]],

    "Torso": [          [179, 10, 36], [50, 50, 50], [244, 244, 255], [30, 30, 30], [64, 64, 255]],

    "Head": [           [179, 10, 36], [30, 30, 30], [30, 30, 30], [30, 30, 30], [64, 64, 255]],

    "Arm L": [          [179, 10, 36], [179, 10, 36], [179, 10, 36], [50, 50, 50], [30, 224, 244]],
    "Arm R": [          [10, 49, 97], [179, 10, 36], [179, 10, 36], [50, 50, 50], [30, 224, 244]],

    "Wpn L": [          [179, 128, 36], [90, 64, 18], [30, 30, 30], [30, 30, 30], [30, 224, 244]],
    "Wpn R": [          [179, 128, 36], [90, 64, 18], [30, 30, 30], [30, 30, 30], [30, 224, 244]],

    "Shoulder L": DEFAULT_PALETTE,
    "Shoulder R": DEFAULT_PALETTE,

    "Arm Shoulder L": [[196, 196, 196], [32, 32, 32], [255//5*3, 215//5*3, 0], [32, 32, 32], [196, 0, 196]],
    "Arm Shoulder R": [[196, 196, 196], [255//5*3, 215//5*3, 0], [255//5*3, 215//5*3, 0], [32, 32, 32], [196, 0, 196]],
},
    "George W Bush"]
blazing_chandelier = [
    #
    #   CM-Basalt/BR-4IN
    #   GE-
    #   RD-
    #   BO-
    # [234, 207, 78]
    [
        LR_LAURIERS, TO_BITS, HD_LAURIERS, AM_KOCC_BARMA_L, AM_KOCC_BARMA_R, EW_UNIBIT_L, FL_CHORIZO_R, SD_XOLE_R, EW_GNU_L
     ],
    {
    "Leg": [            [60, 60, 60], [53, 54, 54], [30, 30, 30], [31, 29, 29], [234, 207, 78]],

    "Torso": [          [170*0.8, 197*0.8, 223*0.8], [120*0.8, 118*0.8, 183*0.8], [119*0.8, 160*0.8, 210*0.8], [20, 20, 20], [234, 207, 78]],

    "Head": [           [1, 1, 1], [116, 114, 175], [212, 212, 212], [120, 118, 183], [234, 207, 78]],

    "Arm L": [          [170, 197, 223], [120, 118, 183], [119, 160, 210], [20, 20, 20], [234, 207, 78]],
    "Arm R": [          [170, 197, 223], [120, 118, 183], [119, 160, 210], [20, 20, 20], [234, 207, 78]],

    "Wpn L": [          [224, 224, 224], [180, 204, 204], [196, 196, 196], [255, 255, 255], [234, 207, 78]],
    "Wpn R": [          [224, 224, 224], [180, 204, 204], [196, 196, 196], [255, 255, 255], [170*0.8, 197*0.8, 223*0.8]],

    "Shoulder L": [     [224, 224, 224], [180, 204, 204], [196, 196, 196], [255, 255, 255], [234, 207, 78]],
    "Shoulder R": [     [224, 224, 224], [180, 204, 204], [196, 196, 196], [255, 255, 255], [234, 207, 78]],

    "Arm Shoulder L": [[224, 224, 224], [180, 204, 204], [196, 196, 196], [255, 255, 255], [234, 207, 78]],
    "Arm Shoulder R": [[224, 224, 224], [180, 204, 204], [196, 196, 196], [255, 255, 255], [234, 207, 78]],
},
    "Blazing Chandelier"]

emperors_edict = [
    #
    #   CM-Alnilam
    #   GE-Betelgeuse
    #   RD-
    #   BO-Saiph
    [
        {"Type": "Leg", "Sprite": get_sprite_stack_list(lb_rohan_sprite, 38), "Animation": list_sprite_stack(lb_rohan_animation, 38), "Name": "LB-Rohan"},
        {"Type": "Torso", "Sprite": get_sprite_stack_list(get_image('Sprites/Mech parts/TO-Orion.png'), 64), "Name": "TO-Orion"},
        {"Type": "Head", "Sprite": get_sprite_stack_list(get_image('Sprites/Mech parts/HD-Orion.png'), 17), "Name": "HD-Orion"},
        {"Type": "Arm L", "Sprite": invert_sprite_stack('Sprites/Mech parts/AM-Orion.png', 27), "Name": "AM-Orion"},
        {"Type": "Arm R", "Sprite": get_sprite_stack_list(get_image('Sprites/Mech parts/AW-BL-Bellatrix.png'), 58), "Name": "AW-BL-Bellatrix"},
        MG_FINGER_L,
        {"Type": "Arm Shoulder R", "Sprite": get_sprite_stack_list(get_image('Sprites/Mech parts/ML-Hadean.png'), 15), "Name": "ML-Hadean"},
        {"Type": "Arm Shoulder L", "Sprite": get_sprite_stack_list(get_image('Sprites/Mech parts/CA-Geometrie.png'), 10), "Name": "CA-Geometrie"},
    ],
    {
    "Leg": [            [255//5*3, 215//5*3, 0], [255//5*1, 215//5*1, 0], [0, 5, 20], [1, 1, 1], [196, 0, 196]],

    # "Torso": [          [5, 10, 40], [255//3*2, 215//3*2, 0], [0, 5, 20], [1, 1, 1], [196, 0, 196]],
    "Torso": [          [5, 10, 40], [255//5*2, 0, 215//5*2], [0, 5, 20], [1, 1, 1], [196, 0, 196]],

    "Head": [           [255//3*2, 215//3*2, 0], [5, 10, 40], [5, 10, 40], [26, 26, 26], [196, 0, 196]],

    "Arm L": [          [2, 7, 30], [255//5*3, 215//5*3, 0], [255//5*2, 215//5*2, 0], [1, 1, 1], [196, 0, 196]],
    "Arm R": [          [2, 7, 30], [255//5*3, 215//5*3, 0], [255//5*2, 215//5*2, 0], [255//5*2, 215//5*2, 0], [196, 0, 196]],

    "Wpn L": [          [255//5*2, 215//5*2, 0], [255//5*1, 0, 215//5*1], [5, 10, 40], [32, 32, 32], [196, 0, 196]],

    "Wpn R": [          [96, 96, 96], [48, 48, 48], [32, 32, 32], [16, 16, 16], [249, 113, 42]],

    "Shoulder L": [     [96, 96, 96], [48, 48, 48], [32, 32, 32], [16, 16, 16], [226, 103, 38]],
    "Shoulder R": [     [141, 117, 58], [99, 50, 50], [45, 45, 45], [29, 29, 29], [249, 113, 42]],

    "Arm Shoulder L": [[196, 196, 196], [32, 32, 32], [255//5*3, 215//5*3, 0], [32, 32, 32], [196, 0, 196]],
    "Arm Shoulder R": [[196, 196, 196], [255//5*3, 215//5*3, 0], [255//5*3, 215//5*3, 0], [32, 32, 32], [196, 0, 196]],
},
    "Emperor's Edict"]
nut_buster = [
    #   HD-

    #   GT-Crust
    #   GT-Crust
    #   ML-Kinderwurst
    #

    #
    #   CM-
    #   GE-
    #   RD-
    #   BO-
    [
        {"Type": "Leg", "Sprite": get_sprite_stack_list(get_image('Sprites/Mech parts/LQ-Igneous.png'), 85), "Animation": list_sprite_stack(lb_rohan_animation, 38), "Name": "LQ-Igneous"},
        TO_FITCH,
        {"Type": "Head", "Sprite": get_sprite_stack_list(get_image('Sprites/Mech parts/HD-Igneous.png'), 12), "Name": "HD-Igneous"},
        AM_KOCC_BARMA_L, AM_KOCC_BARMA_R,
    ],
    {
    "Leg": [            [232, 96, 0], [53, 54, 54], [255, 255, 255], [31, 29, 29], [234, 207, 78]],
    "Torso": [          [232, 96, 0], [255, 255, 255], [53, 54, 54], [31, 29, 29], [234, 207, 78]],
    "Head": [           [255, 255, 255], [53, 54, 54], [255, 255, 255], [31, 29, 29], [234, 207, 78]],
    "Arm L": [          [232, 96, 0], [53, 54, 54], [232, 96, 0], [31, 29, 29], [234, 207, 78]],
    "Arm R": [          [255, 255, 255], [53, 54, 54], [255, 255, 255], [31, 29, 29], [234, 207, 78]],

    "Wpn L": [          [255//5*2, 215//5*2, 0], [255//5*1, 0, 215//5*1], [5, 10, 40], [32, 32, 32], [196, 0, 196]],
    "Wpn R": [          [96, 96, 96], [48, 48, 48], [32, 32, 32], [16, 16, 16], [249, 113, 42]],

    "Shoulder L": [     [96, 96, 96], [48, 48, 48], [32, 32, 32], [16, 16, 16], [226, 103, 38]],
    "Shoulder R": [     [141, 117, 58], [99, 50, 50], [45, 45, 45], [29, 29, 29], [249, 113, 42]],

    "Arm Shoulder L": [[196, 196, 196], [32, 32, 32], [255//5*3, 215//5*3, 0], [32, 32, 32], [196, 0, 196]],
    "Arm Shoulder R": [[196, 196, 196], [255//5*3, 215//5*3, 0], [255//5*3, 215//5*3, 0], [32, 32, 32], [196, 0, 196]],
},
    "Nut Buster"
]
middle_roadington = [
    #
    #   CM-
    #   GE-
    #   RD-
    #   BO-
    [
        LQ_FORBES,
        {"Type": "Torso", "Sprite": get_sprite_stack_list(get_image('Sprites/Mech parts/TO-Mantle.png'), 25), "Name": "TO-Mantle"},
        {"Type": "Head", "Sprite": get_sprite_stack_list(get_image('Sprites/Mech parts/HD-T. More.png'), 16), "Name": "HD-T. More"},

        {"Type": "Arm L", "Sprite": invert_sprite_stack('Sprites/Mech parts/AM-Descartes.png', 30), "Name": "AM-Descartes"},
        {"Type": "Arm R", "Sprite": get_sprite_stack_list(get_image('Sprites/Mech parts/AM-Descartes.png'), 30), "Name": "AM-Descartes"},

        {"Type": "Wpn L", "Sprite": invert_sprite_stack('Sprites/Mech parts/ML-Khand.png', 32), "Name": "ML-Khand"},
        SD_SHIELD_R,
        ST_ELLIOT_R,
        RG_RHUN_L,
    ],
    {
    "Leg": [            [96*0.8, 85*0.8, 44*0.8], [127*0.8, 130*0.8, 92*0.8], [96*0.8, 85*0.8, 44*0.8], [31, 29, 29], [244, 80, 57]],
    "Torso": [          [67, 112, 37], [127, 130, 92], [96, 85, 44], [31, 29, 29], [234, 207, 78]],
    "Head": [           [67, 112, 37], [127, 130, 92], [96, 85, 44], [31, 29, 29], [244, 80, 57]],
    "Arm L": [          [67, 112, 37], [127, 130, 92], [96, 85, 44], [31, 29, 29], [234, 207, 78]],
    "Arm R": [          [67, 112, 37], [127, 130, 92], [96, 85, 44], [31, 29, 29], [234, 207, 78]],

    "Wpn L": [          [60, 60, 60], [53, 54, 54], [30, 30, 30], [31, 29, 29], [234, 207, 78]],
    "Wpn R": [          [60, 60, 60], [53, 54, 54], [30, 30, 30], [31, 29, 29], [234, 207, 78]],
    "Shoulder L": [     [60, 60, 60], [53, 54, 54], [30, 30, 30], [31, 29, 29], [234, 207, 78]],
    "Shoulder R": [     [141, 117, 58], [99, 50, 50], [45, 45, 45], [29, 29, 29], [249, 113, 42]],

    "Arm Shoulder L": [ [0, 0, 0], [0, 0, 0], [0, 0, 0], [0, 0, 0], [0, 0, 0]],
    "Arm Shoulder R": [ [0, 0, 0], [0, 0, 0], [0, 0, 0], [0, 0, 0], [0, 0, 0]],
},
    "Middle Roadington"
]

tank_sample = [
    #
    #   CM-
    #   GE-
    #   RD-
    #   BO-
    [LT_FITCH, TO_SUPREMATIE, HD_FRISCH, AW_CA_TEPHRA_L, AW_CA_TEPHRA_R, ST_ELLIOT_R, ST_ELLIOT_L],
    {
    "Leg": [            [75,55,30], [100, 0, 50], [100, 75, 45], [40,12,2], [249, 113, 42]],

    "Torso": [          [75,55,30], [100, 0, 50], [37, 37, 37], [40,12,2], [226, 103, 38]],
    "Head": [           [141, 117, 58], [45, 45, 45], [99, 50, 50], [40,12,2], [249, 113, 42]],
    "Arm L": [          [128, 106, 53], [41, 41, 41], [90, 45, 45], [40,12,2], [226, 103, 38]],
    "Arm R": [          [128, 106, 53], [41, 41, 41], [90, 45, 45], [40,12,2], [226, 103, 38]],

    "Wpn L": [          [0, 0, 0], [0, 0, 0], [0, 0, 0], [0, 0, 0], [0, 0, 0]],
    "Wpn R": [          [0, 0, 0], [0, 0, 0], [0, 0, 0], [0, 0, 0], [0, 0, 0]],

    "Shoulder L": [     [141, 117, 58], [99, 50, 50], [45, 45, 45], [29, 29, 29], [249, 113, 42]],
    "Shoulder R": [     [141, 117, 58], [99, 50, 50], [45, 45, 45], [29, 29, 29], [249, 113, 42]],

    "Arm Shoulder L": [ [0, 0, 0], [0, 0, 0], [0, 0, 0], [0, 0, 0], [0, 0, 0]],
    "Arm Shoulder R": [ [0, 0, 0], [0, 0, 0], [0, 0, 0], [0, 0, 0], [0, 0, 0]],
    },
    "Type 61"
]

pec = tank_sample


def gradient_rect( window, left_colour, right_colour, target_rect ):
    colour_rect = pg.Surface( ( 2, 2 ) )                                   # tiny! 2x2 bitmap
    pg.draw.line( colour_rect, left_colour,  ( 0,0 ), ( 0,1 ) )            # left colour line
    pg.draw.line( colour_rect, right_colour, ( 1,0 ), ( 1,1 ) )            # right colour line
    colour_rect = pg.transform.smoothscale( colour_rect, ( target_rect.width, target_rect.height ) )  # stretch!
    window.blit( colour_rect, target_rect )


def fucks(fps=60):
    background_func = lambda x: 128 + math.sin(x/100) * 128
    clock = pg.time.Clock()
    win = pg.display.set_mode((500, 296))
    t = 1
    rendered_mech = Mech(
        pec[0], pec[1], pec[2], [112, 144]
    )
    delta_time = 0
    while True:
        events = pg.event.get()
        for event in events:
            if event.type == pg.QUIT:
                quit()

        keys = pg.key.get_pressed()

        # Draw
        # for x in range(1):
        # win.fill([background_func(t) for p in range(3)])
        # win.fill([background_func(t) for p in range(3)])
        gradient_rect(win, (128, 128, 144), (45, 35, 35), pg.Rect(0, 0, 500, 296))
        rendered_mech.draw(win, t)

        # Draw information about the mech
        info_zero = [240, 20]
        pg.draw.rect(win, (25, 25, 25), [info_zero[0]-8, info_zero[1] - 8, 256, 256])

        write_text(win, 'fuk', rendered_mech.name, (64, 224, 0), [info_zero[0], info_zero[1]], [0, 0])
        for count, info in enumerate(rendered_mech.mech_parts):
            y = info_zero[1] + 18 * (count+1)
            write_text(win, 'sma', info, (64, 224, 0), [info_zero[0], y], [0, 0])
            write_text(win, 'sma', f'{rendered_mech.mech_parts[info]["Name"]}', (64, 224, 0), [info_zero[0]+ 80, y], [0, 0])
            for count_palette, col in enumerate(rendered_mech.mech_parts[info]["palette"]):
                pg.draw.rect(win, col, [info_zero[0]+ 32 * count_palette, y + 9, 32, 8])

        # Do menu stuff here

        pg.display.update()
        # mod = math.cos(t/6) * 40
        delta_time = clock.tick(fps) / 17
        t += 1.75 * delta_time

    #


fucks()
